import csv
import io
from collections import defaultdict
from datetime import datetime
from decimal import Decimal

from flask import render_template, redirect, url_for, flash, request, Response
from flask_login import login_required
from sqlalchemy import extract, or_

from app import db
from app.refunds import refunds_bp
from app.refunds.forms import RefundCaseForm
from app.models import (
    RefundCase, MasterBank, MasterSRO, MasterDocumentType,
    MasterStampType, MasterSection, MasterDeductionRate, OfficeInfo
)

STATUS_META = {
    'completed': {'label': 'पूर्ण', 'class': 'status-completed'},
    'in-review': {'label': 'परीक्षणात', 'class': 'status-review'},
    'pending': {'label': 'प्रलंबित', 'class': 'status-pending'}
}

MONTH_CHOICES = [
    {'value': 1, 'label': 'जानेवारी'},
    {'value': 2, 'label': 'फेब्रुवारी'},
    {'value': 3, 'label': 'मार्च'},
    {'value': 4, 'label': 'एप्रिल'},
    {'value': 5, 'label': 'मे'},
    {'value': 6, 'label': 'जून'},
    {'value': 7, 'label': 'जुलै'},
    {'value': 8, 'label': 'ऑगस्ट'},
    {'value': 9, 'label': 'सप्टेंबर'},
    {'value': 10, 'label': 'ऑक्टोबर'},
    {'value': 11, 'label': 'नोव्हेंबर'},
    {'value': 12, 'label': 'डिसेंबर'}
]


def _format_date(dt: datetime | None) -> str:
    if not dt:
        return '—'
    months = ['जाने', 'फेब', 'मार्च', 'एप्रि', 'मे', 'जून', 'जुलै', 'ऑग', 'सप्ट', 'ऑक्ट', 'नोव्ह', 'डिस']
    return f"{dt.day:02d} {months[dt.month - 1]} {dt.year}"


def _format_currency(amount) -> str:
    if amount is None:
        return '₹ 0.00'
    return f"₹ {Decimal(amount):,.2f}"


def _status_slug(case: RefundCase) -> str:
    if case.stamp_order_date or case.registration_fee_order_date:
        return 'completed'
    if case.scrutiny_date or case.deface_date or case.stamp_remark_submission_date:
        return 'in-review'
    return 'pending'

def calculate_deduction(stamp_amount, registration_fee, rate_type, rate_value):
    """Calculate deduction based on business rules"""
    stamp_amount = Decimal(str(stamp_amount))
    registration_fee = Decimal(str(registration_fee))
    
    if rate_type == 'STAMP_PAPER':
        # 10% deduction
        deduction = stamp_amount * Decimal('0.10')
    elif rate_type == 'SLAB':
        # Slab-based deduction
        if stamp_amount <= 20000:
            deduction = Decimal('200')
        elif stamp_amount <= 100000:
            deduction = stamp_amount * Decimal('0.01')
        else:
            deduction = Decimal('1000')
    elif rate_type == 'PERCENT':
        deduction = stamp_amount * (Decimal(str(rate_value)) / Decimal('100'))
    elif rate_type == 'FIXED':
        deduction = Decimal(str(rate_value))
    else:
        deduction = Decimal('0')
    
    # Round to integer
    deduction = deduction.quantize(Decimal('1'))
    
    # Calculate refund amounts
    stamp_refund = stamp_amount - deduction
    total_amount = stamp_amount + registration_fee
    registration_fee_refund = registration_fee  # Assuming full refund of registration fee
    total_refund = stamp_refund + registration_fee_refund

    return {
        'total_amount': total_amount,
        'deduction_amount': deduction,
        'stamp_refund_amount': stamp_refund,
        'registration_fee_refund': registration_fee_refund,
        'total_refund_amount': total_refund
    }


def _build_csv_response(cases):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Case Number', 'Applicant', 'Submission Date', 'Stamp Amount', 'Registration Fee',
        'Deduction', 'Stamp Refund', 'Registration Fee Refund', 'Total Refund', 'Status'
    ])
    for case in cases:
        submission = case.physical_submission_date or case.online_application_date or case.created_at
        writer.writerow([
            case.case_number,
            case.party_name,
            submission.strftime('%Y-%m-%d') if submission else '',
            case.stamp_amount or 0,
            case.registration_fee or 0,
            case.deduction_amount or 0,
            case.stamp_refund_amount or 0,
            case.registration_fee_refund or 0,
            case.total_refund_amount or 0,
            _status_slug(case)
        ])

    response = Response(output.getvalue(), mimetype='text/csv')
    filename = f"refunds_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'
    return response

@refunds_bp.route('/list')
@login_required
def list_refunds():
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    applicant = request.args.get('applicant', '', type=str).strip()
    case_number = request.args.get('case_number', '', type=str).strip()

    query = RefundCase.query

    if month:
        query = query.filter(or_(
            extract('month', RefundCase.physical_submission_date) == month,
            extract('month', RefundCase.online_application_date) == month,
            extract('month', RefundCase.created_at) == month
        ))
    if year:
        query = query.filter(or_(
            extract('year', RefundCase.physical_submission_date) == year,
            extract('year', RefundCase.online_application_date) == year,
            extract('year', RefundCase.created_at) == year
        ))
    if applicant:
        query = query.filter(RefundCase.party_name.ilike(f"%{applicant}%"))
    if case_number:
        query = query.filter(RefundCase.case_number.ilike(f"%{case_number}%"))

    cases = query.order_by(RefundCase.created_at.desc()).all()

    if request.args.get('export') == 'csv':
        return _build_csv_response(cases)

    status_counts = defaultdict(int)
    total_refund = Decimal('0')
    case_rows = []
    column_totals = {
        'stamp_amount': Decimal('0'),
        'registration_fee': Decimal('0'),
        'deduction_amount': Decimal('0'),
        'stamp_refund_amount': Decimal('0'),
        'registration_fee_refund': Decimal('0'),
        'total_refund_amount': Decimal('0')
    }

    for case in cases:
        slug = _status_slug(case)
        status_counts[slug] += 1
        total_refund += Decimal(case.total_refund_amount or 0)
        column_totals['stamp_amount'] += Decimal(case.stamp_amount or 0)
        column_totals['registration_fee'] += Decimal(case.registration_fee or 0)
        column_totals['deduction_amount'] += Decimal(case.deduction_amount or 0)
        column_totals['stamp_refund_amount'] += Decimal(case.stamp_refund_amount or 0)
        column_totals['registration_fee_refund'] += Decimal(case.registration_fee_refund or 0)
        column_totals['total_refund_amount'] += Decimal(case.total_refund_amount or 0)
        case_rows.append({
            'id': case.id,
            'case_number': case.case_number or f"RFC-{case.id:04d}",
            'party_name': case.party_name,
            'submission_date': _format_date(case.physical_submission_date) or _format_date(case.online_application_date or case.created_at),
            'stamp_amount': _format_currency(case.stamp_amount),
            'registration_fee': _format_currency(case.registration_fee),
            'deduction_amount': _format_currency(case.deduction_amount),
            'stamp_refund_amount': _format_currency(case.stamp_refund_amount),
            'registration_fee_refund': _format_currency(case.registration_fee_refund),
            'total_refund_amount': _format_currency(case.total_refund_amount),
            'status_slug': slug,
            'status_label': STATUS_META[slug]['label'],
            'status_class': STATUS_META[slug]['class'],
            'view_url': url_for('refunds.edit_refund', id=case.id),
            'edit_url': url_for('refunds.edit_refund', id=case.id),
            'delete_url': url_for('refunds.delete_refund', id=case.id)
        })

    summary = {
        'total_cases': len(cases),
        'pending': status_counts['pending'],
        'in_review': status_counts['in-review'],
        'completed': status_counts['completed'],
        'total_refund': _format_currency(total_refund)
    }

    totals = {key: _format_currency(value) for key, value in column_totals.items()}

    current_year = datetime.now().year
    year_choices = [current_year - i for i in range(6)]
    filter_values = {
        'month': month,
        'year': year,
        'applicant': applicant,
        'case_number': case_number
    }

    export_params = {}
    if month:
        export_params['month'] = month
    if year:
        export_params['year'] = year
    if applicant:
        export_params['applicant'] = applicant
    if case_number:
        export_params['case_number'] = case_number
    export_params['export'] = 'csv'
    export_url = url_for('refunds.list_refunds', **export_params)

    return render_template(
        'refunds_list.html',
        title='परतावा अभिलेख सुची',
        cases=case_rows,
        summary=summary,
        status_meta=STATUS_META,
        totals=totals,
        month_choices=MONTH_CHOICES,
        year_choices=year_choices,
        filter_values=filter_values,
        export_url=export_url
    )

@refunds_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_refund():
    form = RefundCaseForm()
    
    # Populate dropdowns
    form.bank_id.choices = [(b.id, b.bank_name) for b in MasterBank.query.all()]
    form.sro_id.choices = [(s.id, s.office_name) for s in MasterSRO.query.all()]
    form.document_type_id.choices = [(d.id, d.document_type) for d in MasterDocumentType.query.all()]
    form.stamp_type_id.choices = [(s.id, s.stamp_type) for s in MasterStampType.query.all()]
    form.section_id.choices = [(s.id, s.section_name) for s in MasterSection.query.all()]
    form.deduction_rate_id.choices = [(d.id, d.rate_name) for d in MasterDeductionRate.query.all()]
    
    if form.validate_on_submit():
        # Get deduction rate details
        rate = MasterDeductionRate.query.get(form.deduction_rate_id.data)
        
        # Calculate amounts
        calculations = calculate_deduction(
            form.stamp_amount.data,
            form.registration_fee.data,
            rate.rate_type,
            rate.rate_value
        )
        
        # Generate case number (simple auto-increment)
        last_case = RefundCase.query.order_by(RefundCase.id.desc()).first()
        case_num = f"RFC-{(last_case.id + 1) if last_case else 1:04d}"
        
        refund_case = RefundCase(
            case_number=case_num,
            party_name=form.party_name.data,
            party_address=form.party_address.data,
            bank_id=form.bank_id.data,
            bank_account_number=form.bank_account_number.data,
            bank_ifsc=form.bank_ifsc.data,
            mobile_number=form.mobile_number.data,
            stamp_purchase_date=form.stamp_purchase_date.data,
            sro_id=form.sro_id.data,
            document_type_id=form.document_type_id.data,
            stamp_type_id=form.stamp_type_id.data,
            stamp_cin=form.stamp_cin.data,
            stamp_grn=form.stamp_grn.data,
            stamp_scroll=form.stamp_scroll.data,
            stamp_cin_grn_scroll_date=form.stamp_cin_grn_scroll_date.data,
            online_application_date=form.online_application_date.data,
            online_application_number=form.online_application_number.data,
            physical_submission_date=form.physical_submission_date.data,
            refund_reason=form.refund_reason.data,
            section_id=form.section_id.data,
            total_pieces=form.total_pieces.data,
            deduction_rate_id=form.deduction_rate_id.data,
            stamp_amount=form.stamp_amount.data,
            registration_fee=form.registration_fee.data,
            total_amount=calculations['total_amount'],
            deduction_amount=calculations['deduction_amount'],
            stamp_refund_amount=calculations['stamp_refund_amount'],
            registration_fee_refund=calculations['registration_fee_refund'],
            total_refund_amount=calculations['total_refund_amount'],
            doc_gazette_31072024=form.doc_gazette_31072024.data,
            doc_circular_13072011=form.doc_circular_13072011.data,
            doc_gr_24072013=form.doc_gr_24072013.data,
            doc_stamp_genuineness=form.doc_stamp_genuineness.data,
            doc_treasury_certificate=form.doc_treasury_certificate.data,
            doc_affidavit=form.doc_affidavit.data,
            doc_statement=form.doc_statement.data,
            doc_executed=form.doc_executed.data,
            doc_unregistered=form.doc_unregistered.data,
            deface_number=form.deface_number.data,
            deface_date=form.deface_date.data,
            # Removed office-processing date fields per form changes
        )
        
        db.session.add(refund_case)
        db.session.commit()
        flash(f'प्रकरण {case_num} यशस्वीरित्या जोडले.', 'success')

        if refund_case.stamp_amount and refund_case.stamp_amount > 500000:
            flash('मुद्रांक रक्कम ₹ 5,00,000 पेक्षा जास्त आहे. कृपया प्रकरण मा. नोंदणी उपमहानिरीक्षक/मा. नोंदणी महानिरीक्षक, पुणे यांना पाठवा. पत्र तयार करण्यात आले आहे.', 'warning')
            return redirect(url_for('refunds.forward_letter', id=refund_case.id))

        return redirect(url_for('refunds.list_refunds'))
    
    return render_template('refunds_add.html', title='नवीन रिफंड प्रकरण', form=form, is_edit=False)

@refunds_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_refund(id):
    refund_case = RefundCase.query.get_or_404(id)
    form = RefundCaseForm(obj=refund_case)
    
    # Populate dropdowns
    form.bank_id.choices = [(b.id, b.bank_name) for b in MasterBank.query.all()]
    form.sro_id.choices = [(s.id, s.office_name) for s in MasterSRO.query.all()]
    form.document_type_id.choices = [(d.id, d.document_type) for d in MasterDocumentType.query.all()]
    form.stamp_type_id.choices = [(s.id, s.stamp_type) for s in MasterStampType.query.all()]
    form.section_id.choices = [(s.id, s.section_name) for s in MasterSection.query.all()]
    form.deduction_rate_id.choices = [(d.id, d.rate_name) for d in MasterDeductionRate.query.all()]
    
    if form.validate_on_submit():
        # Get deduction rate details
        rate = MasterDeductionRate.query.get(form.deduction_rate_id.data)
        
        # Calculate amounts
        calculations = calculate_deduction(
            form.stamp_amount.data,
            form.registration_fee.data,
            rate.rate_type,
            rate.rate_value
        )
        
        # Update fields
        form.populate_obj(refund_case)
        refund_case.total_amount = calculations['total_amount']
        refund_case.deduction_amount = calculations['deduction_amount']
        refund_case.stamp_refund_amount = calculations['stamp_refund_amount']
        refund_case.registration_fee_refund = calculations['registration_fee_refund']
        refund_case.total_refund_amount = calculations['total_refund_amount']
        
        db.session.commit()
        flash('परतावा अर्ज यशस्वीरित्या अपडेट करण्यात आला.', 'success')
        return redirect(url_for('refunds.list_refunds'))
    
    return render_template(
        'refunds/refund_edit.html',
        title='परतावा अर्ज संपादन',
        form=form,
        refund=refund_case
    )

@refunds_bp.route('/delete/<int:id>')
@login_required
def delete_refund(id):
    refund_case = RefundCase.query.get_or_404(id)
    db.session.delete(refund_case)
    db.session.commit()
    flash('प्रकरण हटवले.', 'success')
    return redirect(url_for('refunds.list_refunds'))

@refunds_bp.route('/forward-letter/<int:id>')
@login_required
def forward_letter(id):
    case = RefundCase.query.get_or_404(id)
    office = OfficeInfo.query.first()
    return render_template('refunds/forward_letter.html', title='प्रेषण पत्र', case=case, office=office)

@refunds_bp.route('/api/deduction-rate/<int:id>')
@login_required
def get_deduction_rate(id):
    """API endpoint to get deduction rate details for client-side calculation"""
    from flask import jsonify
    rate = MasterDeductionRate.query.get_or_404(id)
    return jsonify({
        'id': rate.id,
        'rate_name': rate.rate_name,
        'rate_type': rate.rate_type,
        'rate_value': float(rate.rate_value) if rate.rate_value else 0
    })
