from flask import render_template, request, flash
from flask_login import login_required
from app.reports import reports_bp
from app.reports.forms import ReportFilterForm
from app.models import RefundCase, MasterSRO, MasterStampType, MasterBank, MasterDocumentType, MasterSection
from sqlalchemy import extract, and_

@reports_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    form = ReportFilterForm()
    
    # Populate dynamic choices
    form.sro_id.choices = [(0, 'सर्व कार्यालये')] + [(s.id, s.office_name) for s in MasterSRO.query.order_by(MasterSRO.office_name).all()]
    form.stamp_type_id.choices = [(0, 'सर्व प्रकार')] + [(s.id, s.stamp_type) for s in MasterStampType.query.order_by(MasterStampType.stamp_type).all()]
    form.bank_id.choices = [(0, 'सर्व बँका')] + [(b.id, b.bank_name) for b in MasterBank.query.order_by(MasterBank.bank_name).all()]
    form.document_type_id.choices = [(0, 'सर्व दस्तऐवज प्रकार')] + [(d.id, d.document_type) for d in MasterDocumentType.query.order_by(MasterDocumentType.document_type).all()]
    form.section_id.choices = [(0, 'सर्व कलमे')] + [(s.id, s.section_name) for s in MasterSection.query.order_by(MasterSection.section_name).all()]
    
    # Pre-select report type from query parameter
    report_type_param = request.args.get('type')
    if report_type_param and request.method == 'GET':
        form.report_type.data = report_type_param
    
    results = None
    report_title = "अहवाल"

    
    if form.validate_on_submit():
        report_type = form.report_type.data
        query = RefundCase.query
        
        if report_type == 'date_range':
            if form.from_date.data and form.to_date.data:
                query = query.filter(RefundCase.created_at.between(form.from_date.data, form.to_date.data))
                report_title = f"दिनांक {form.from_date.data} ते {form.to_date.data} पर्यंतचा अहवाल"
            else:
                flash('कृपया दोन्ही दिनांक निवडा.', 'warning')
                
        elif report_type == 'month_wise':
            if form.month.data and form.year.data:
                query = query.filter(extract('month', RefundCase.created_at) == form.month.data,
                                     extract('year', RefundCase.created_at) == form.year.data)
                report_title = f"माहे {dict(form.month.choices).get(form.month.data)} {form.year.data} चा अहवाल"
            else:
                flash('कृपया महिना आणि वर्ष निवडा.', 'warning')
                
        elif report_type == 'year_wise':
            if form.year.data:
                query = query.filter(extract('year', RefundCase.created_at) == form.year.data)
                report_title = f"सन {form.year.data} चा वार्षिक अहवाल"
            else:
                flash('कृपया वर्ष निवडा.', 'warning')
                
        elif report_type == 'office_wise':
            if form.sro_id.data and form.sro_id.data != 0:
                query = query.filter(RefundCase.sro_id == form.sro_id.data)
                sro_name = MasterSRO.query.get(form.sro_id.data).office_name
                report_title = f"कार्यालय: {sro_name} - अहवाल"
            else:
                # If 0 (All) is selected, we might want to group by office or just show all
                report_title = "सर्व कार्यालय निहाय अहवाल"
                
        elif report_type == 'stamp_wise':
            if form.stamp_type_id.data and form.stamp_type_id.data != 0:
                query = query.filter(RefundCase.stamp_type_id == form.stamp_type_id.data)
                stamp_name = MasterStampType.query.get(form.stamp_type_id.data).stamp_type
                report_title = f"मुद्रांक प्रकार: {stamp_name} - अहवाल"
            else:
                report_title = "सर्व मुद्रांक प्रकारानुसार अहवाल"

        elif report_type == 'custom_search':
            report_title = "तपशीलवार शोध अहवाल"
            filters = []
            
            if form.case_number.data:
                filters.append(RefundCase.case_number.ilike(f"%{form.case_number.data}%"))
            if form.party_name.data:
                filters.append(RefundCase.party_name.ilike(f"%{form.party_name.data}%"))
            if form.bank_id.data and form.bank_id.data != 0:
                filters.append(RefundCase.bank_id == form.bank_id.data)
            if form.document_type_id.data and form.document_type_id.data != 0:
                filters.append(RefundCase.document_type_id == form.document_type_id.data)
            if form.section_id.data and form.section_id.data != 0:
                filters.append(RefundCase.section_id == form.section_id.data)
            if form.sro_id.data and form.sro_id.data != 0:
                filters.append(RefundCase.sro_id == form.sro_id.data)
            if form.stamp_type_id.data and form.stamp_type_id.data != 0:
                filters.append(RefundCase.stamp_type_id == form.stamp_type_id.data)
            if form.min_amount.data:
                filters.append(RefundCase.total_refund_amount >= form.min_amount.data)
            if form.max_amount.data:
                filters.append(RefundCase.total_refund_amount <= form.max_amount.data)
            
            if filters:
                query = query.filter(and_(*filters))
        
        results = query.order_by(RefundCase.created_at.desc()).all()
        
        if not results:
            flash('निवडलेल्या निकषांनुसार कोणतीही माहिती आढळली नाही.', 'info')
            
    return render_template('reports/index.html', title='अहवाल', form=form, results=results, report_title=report_title)
