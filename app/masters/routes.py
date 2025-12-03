from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app import db
from app.masters import masters_bp
from app.masters.forms import (
    BankForm, SROForm, DocumentTypeForm, StampTypeForm, 
    SectionForm, DeductionRateForm, OfficeInfoForm, UserForm
)
from app.models import (
    MasterBank, MasterSRO, MasterDocumentType, MasterStampType, 
    MasterSection, MasterDeductionRate, OfficeInfo, User
)


RATE_TYPE_LABELS = {
    'FIXED': 'निश्चित रक्कम',
    'PERCENT': 'टक्केवारी',
    'SLAB': 'स्लॅब',
    'STAMP_PAPER': 'स्टॅम्प पेपर'
}


def _master_header(title, subtitle, icon):
    return {
        'title': title,
        'subtitle': subtitle,
        'icon': icon,
        'badge': 'Enterprise Config',
        'meta': 'Marathi • Corporate UI',
        'breadcrumbs': [
            {'label': 'डॅशबोर्ड', 'href': url_for('main.index')},
            {'label': 'व्यावस्थापन', 'href': url_for('masters.index')},
            {'label': title, 'href': None}
        ]
    }


def _sync_fields(target, form, field_names):
    for name in field_names:
        setattr(target, name, getattr(form, name).data)

# --- Dashboard Landing ---
@masters_bp.route('/')
@login_required
def index():
    cards = [
        {
            'id': 'bank_master',
            'title': 'बँकेचे नांव',
            'subtitle': 'अर्जदारांचा बँकेचे नावे व्यवस्थापित करा.',
            'icon': 'account_balance',
            'href': url_for('masters.banks'),
            'accent': '#2563EB'
        },
        {
            'id': 'sro_master',
            'title': 'दुय्यम निबंधक कार्यालय नांव',
            'subtitle': 'SRO (Sub Registrar Office) सूची नोंदवा व संपादित करा.',
            'icon': 'domain',
            'href': url_for('masters.sros'),
            'accent': '#10B981'
        },
        {
            'id': 'document_type_master',
            'title': 'दस्तऐवज प्रकार',
            'subtitle': 'Refund साठी वापरले जाणारे Document Types.',
            'icon': 'description',
            'href': url_for('masters.document_types'),
            'accent': '#F59E0B'
        },
        {
            'id': 'stamp_type_master',
            'title': 'मुद्रांक प्रकार',
            'subtitle': 'Stamp / e-Challan / Paper Types व्यवस्थापित करा.',
            'icon': 'local_atm',
            'href': url_for('masters.stamp_types'),
            'accent': '#EC4899'
        },
        {
            'id': 'section_master',
            'title': 'मुद्रांक अधिनियम कलम',
            'subtitle': 'कायद्यांतील कलमे आणि त्यांचे कोड.',
            'icon': 'gavel',
            'href': url_for('masters.sections'),
            'accent': '#8B5CF6'
        },
        {
            'id': 'deduction_rate_master',
            'title': 'परतावा कपात दर',
            'subtitle': '200, 1%, 1000, 10% इ. नियम येथे परिभाषित करा.',
            'icon': 'percent',
            'href': url_for('masters.deduction_rates'),
            'accent': '#F97316'
        },
        {
            'id': 'office_info_master',
            'title': 'मुद्रांक जिल्हाधिकारी कार्यालयाची माहीती',
            'subtitle': 'कार्यालयाचे नाव, पत्ता, अधिकारी, लिपिक माहिती.',
            'icon': 'business',
            'href': url_for('masters.office_info'),
            'accent': '#0EA5E9'
        },
        {
            'id': 'user_master',
            'title': 'User / Login Master',
            'subtitle': 'सिस्टीम Users व Roles व्यवस्थापन.',
            'icon': 'manage_accounts',
            'href': url_for('masters.users'),
            'accent': '#4B5563'
        }
    ]
    return render_template('masters_index.html', title='व्यावस्थापन', cards=cards)

# --- Banks ---
@masters_bp.route('/banks', methods=['GET', 'POST'])
@login_required
def banks():
    form = BankForm()
    if form.validate_on_submit():
        bank = MasterBank(bank_name=form.bank_name.data)
        db.session.add(bank)
        db.session.commit()
        flash('बँक यशस्वीरित्या जोडली.', 'success')
        return redirect(url_for('masters.banks'))
    
    banks = MasterBank.query.order_by(MasterBank.bank_name.asc()).all()
    header = _master_header('बँक मास्टर', 'अर्जदारांच्या बँकेची नावे जोडा, संपादित करा.', 'account_balance')
    return render_template(
        'masters/bank_form.html',
        title='बँकेचे नांव',
        header=header,
        form=form,
        banks=banks,
        form_action=url_for('masters.banks'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/banks/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_bank(id):
    item = MasterBank.query.get_or_404(id)
    form = BankForm(obj=item)
    if form.validate_on_submit():
        item.bank_name = form.bank_name.data
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.banks'))

    banks = MasterBank.query.order_by(MasterBank.bank_name.asc()).all()
    header = _master_header('बँक Master', 'अर्जदारांच्या बँकेची नावे जोडा, संपादित करा.', 'account_balance')
    return render_template(
        'masters/bank_form.html',
        title='बँक Master',
        header=header,
        form=form,
        banks=banks,
        form_action=url_for('masters.edit_bank', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.bank_name
    )

@masters_bp.route('/banks/delete/<int:id>')
@login_required
def delete_bank(id):
    item = MasterBank.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('बँक हटवली.', 'success')
    return redirect(url_for('masters.banks'))

# --- SRO ---
@masters_bp.route('/sros', methods=['GET', 'POST'])
@login_required
def sros():
    form = SROForm()
    if form.validate_on_submit():
        item = MasterSRO(office_name=form.office_name.data)
        db.session.add(item)
        db.session.commit()
        flash('SRO यशस्वीरित्या जोडले.', 'success')
        return redirect(url_for('masters.sros'))
    items = MasterSRO.query.order_by(MasterSRO.office_name.asc()).all()
    header = _master_header('SRO मास्टर', 'SRO (Sub Registrar Office) नावे जोडा.', 'domain')
    return render_template(
        'masters/sro_form.html',
        title='दुय्यम निबंधक कार्यालय नांव',
        header=header,
        form=form,
        sros=items,
        form_action=url_for('masters.sros'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/sros/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_sro(id):
    item = MasterSRO.query.get_or_404(id)
    form = SROForm(obj=item)
    if form.validate_on_submit():
        item.office_name = form.office_name.data
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.sros'))

    items = MasterSRO.query.order_by(MasterSRO.office_name.asc()).all()
    header = _master_header('दुय्यम निबंधक कार्यालय', 'SRO (Sub Registrar Office) नावे जोडा.', 'domain')
    return render_template(
        'masters/sro_form.html',
        title='SRO Master',
        header=header,
        form=form,
        sros=items,
        form_action=url_for('masters.edit_sro', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.office_name
    )

@masters_bp.route('/sros/delete/<int:id>')
@login_required
def delete_sro(id):
    item = MasterSRO.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('SRO हटवले.', 'success')
    return redirect(url_for('masters.sros'))

# --- Document Types ---
@masters_bp.route('/document-types', methods=['GET', 'POST'])
@login_required
def document_types():
    form = DocumentTypeForm()
    if form.validate_on_submit():
        item = MasterDocumentType(document_type=form.document_type.data)
        db.session.add(item)
        db.session.commit()
        flash('दस्तऐवज प्रकार जोडला.', 'success')
        return redirect(url_for('masters.document_types'))
    items = MasterDocumentType.query.order_by(MasterDocumentType.document_type.asc()).all()
    header = _master_header('दस्तऐवज प्रकार', 'Document Types व्यवस्थापित करा.', 'description')
    return render_template(
        'masters/document_type_form.html',
        title='दस्तऐवज प्रकार',
        header=header,
        form=form,
        document_types=items,
        form_action=url_for('masters.document_types'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/document-types/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_document_type(id):
    item = MasterDocumentType.query.get_or_404(id)
    form = DocumentTypeForm(obj=item)
    if form.validate_on_submit():
        item.document_type = form.document_type.data
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.document_types'))

    items = MasterDocumentType.query.order_by(MasterDocumentType.document_type.asc()).all()
    header = _master_header('दस्तऐवज प्रकार', 'Document Types व्यवस्थापित करा.', 'description')
    return render_template(
        'masters/document_type_form.html',
        title='दस्तऐवज प्रकार',
        header=header,
        form=form,
        document_types=items,
        form_action=url_for('masters.edit_document_type', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.document_type
    )

@masters_bp.route('/document-types/delete/<int:id>')
@login_required
def delete_document_type(id):
    item = MasterDocumentType.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('दस्तऐवज प्रकार हटवला.', 'success')
    return redirect(url_for('masters.document_types'))

# --- Stamp Types ---
@masters_bp.route('/stamp-types', methods=['GET', 'POST'])
@login_required
def stamp_types():
    form = StampTypeForm()
    if form.validate_on_submit():
        item = MasterStampType(stamp_type=form.stamp_type.data)
        db.session.add(item)
        db.session.commit()
        flash('मुद्रांक प्रकार जोडला.', 'success')
        return redirect(url_for('masters.stamp_types'))
    items = MasterStampType.query.order_by(MasterStampType.stamp_type.asc()).all()
    header = _master_header('मुद्रांक प्रकार', 'Stamp, Paper, e-Challan माहिती जोडा.', 'local_atm')
    return render_template(
        'masters/stamp_type_form.html',
        title='मुद्रांक प्रकार',
        header=header,
        form=form,
        stamp_types=items,
        form_action=url_for('masters.stamp_types'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/stamp-types/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_stamp_type(id):
    item = MasterStampType.query.get_or_404(id)
    form = StampTypeForm(obj=item)
    if form.validate_on_submit():
        item.stamp_type = form.stamp_type.data
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.stamp_types'))

    items = MasterStampType.query.order_by(MasterStampType.stamp_type.asc()).all()
    header = _master_header('मुद्रांक प्रकार', 'Stamp, Paper, e-Challan माहिती जोडा.', 'local_atm')
    return render_template(
        'masters/stamp_type_form.html',
        title='मुद्रांक प्रकार',
        header=header,
        form=form,
        stamp_types=items,
        form_action=url_for('masters.edit_stamp_type', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.stamp_type
    )

@masters_bp.route('/stamp-types/delete/<int:id>')
@login_required
def delete_stamp_type(id):
    item = MasterStampType.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('मुद्रांक प्रकार हटवला.', 'success')
    return redirect(url_for('masters.stamp_types'))

# --- Sections ---
@masters_bp.route('/sections', methods=['GET', 'POST'])
@login_required
def sections():
    form = SectionForm()
    if form.validate_on_submit():
        item = MasterSection(
            section_name=form.section_name.data,
            section_description=form.section_description.data
        )
        db.session.add(item)
        db.session.commit()
        flash('कलम जोडले.', 'success')
        return redirect(url_for('masters.sections'))
    items = MasterSection.query.order_by(MasterSection.section_name.asc()).all()
    header = _master_header('कलम मास्टर', 'कायद्यातील Refund संदर्भातील कलमे व्यवस्थापित करा.', 'gavel')
    return render_template(
        'masters/section_form.html',
        title='मुद्रांक अधिनियम कलम',
        header=header,
        form=form,
        sections=items,
        form_action=url_for('masters.sections'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/sections/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_section(id):
    item = MasterSection.query.get_or_404(id)
    form = SectionForm(obj=item)
    if form.validate_on_submit():
        item.section_name = form.section_name.data
        item.section_description = form.section_description.data
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.sections'))

    items = MasterSection.query.order_by(MasterSection.section_name.asc()).all()
    header = _master_header('कलम Master', 'कायद्यातील Refund संदर्भातील कलमे व्यवस्थापित करा.', 'gavel')
    return render_template(
        'masters/section_form.html',
        title='कलम Master',
        header=header,
        form=form,
        sections=items,
        form_action=url_for('masters.edit_section', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.section_name
    )

@masters_bp.route('/sections/delete/<int:id>')
@login_required
def delete_section(id):
    item = MasterSection.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('कलम हटवले.', 'success')
    return redirect(url_for('masters.sections'))

# --- Deduction Rates ---
@masters_bp.route('/deduction-rates', methods=['GET', 'POST'])
@login_required
def deduction_rates():
    form = DeductionRateForm()
    if form.validate_on_submit():
        item = MasterDeductionRate(
            rate_name=form.rate_name.data,
            rate_type=form.rate_type.data,
            rate_value=form.rate_value.data
        )
        db.session.add(item)
        db.session.commit()
        flash('कपात दर जोडला.', 'success')
        return redirect(url_for('masters.deduction_rates'))
    items = MasterDeductionRate.query.order_by(MasterDeductionRate.rate_name.asc()).all()
    header = _master_header('कपात दर मास्टर', 'कपात दर (200₹ / 1% / 1000₹ / 10%) येथे सेट करा.', 'percent')
    return render_template(
        'masters/deduction_form.html',
        title='परतावा कपात दर',
        header=header,
        form=form,
        rates=items,
        rate_type_labels=RATE_TYPE_LABELS,
        form_action=url_for('masters.deduction_rates'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/deduction-rates/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_deduction_rate(id):
    item = MasterDeductionRate.query.get_or_404(id)
    form = DeductionRateForm(obj=item)
    if form.validate_on_submit():
        item.rate_name = form.rate_name.data
        item.rate_type = form.rate_type.data
        item.rate_value = form.rate_value.data
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.deduction_rates'))

    items = MasterDeductionRate.query.order_by(MasterDeductionRate.rate_name.asc()).all()
    header = _master_header('कपात दर Master', 'कपात दर (200₹ / 1% / 1000₹ / 10%) येथे सेट करा.', 'percent')
    return render_template(
        'masters/deduction_form.html',
        title='कपात दर Master',
        header=header,
        form=form,
        rates=items,
        rate_type_labels=RATE_TYPE_LABELS,
        form_action=url_for('masters.edit_deduction_rate', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.rate_name
    )

@masters_bp.route('/deduction-rates/delete/<int:id>', methods=['POST'])
@login_required
def delete_deduction_rate(id):
    item = MasterDeductionRate.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('कपात दर हटवला.', 'success')
    return redirect(url_for('masters.deduction_rates'))


@masters_bp.route('/deduction-rates/bulk-delete', methods=['POST'])
@login_required
def bulk_delete_deduction_rates():
    raw_ids = request.form.get('rate_ids', '')
    id_list = [int(_id) for _id in raw_ids.split(',') if _id.strip().isdigit()]
    if not id_list:
        flash('कुठलीही नोंद निवडलेली नाही.', 'warning')
        return redirect(url_for('masters.deduction_rates'))

    deleted = MasterDeductionRate.query.filter(MasterDeductionRate.id.in_(id_list)).all()
    for rate in deleted:
        db.session.delete(rate)
    db.session.commit()
    flash(f'{len(deleted)} कपात दर हटवले.', 'success')
    return redirect(url_for('masters.deduction_rates'))

# --- Office Info ---
@masters_bp.route('/office-info', methods=['GET', 'POST'])
@login_required
def office_info():
    item = OfficeInfo.query.first()
    if not item:
        item = OfficeInfo()
        db.session.add(item)
        db.session.commit() # Create empty record if not exists
    
    form = OfficeInfoForm(obj=item)
    if form.validate_on_submit():
        form.populate_obj(item)
        db.session.commit()
        flash('कार्यालय माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.office_info'))
    header = _master_header('कार्यालय माहिती मास्टर', 'कार्यालयाचे नाव, पत्ता, अधिकारी यांची माहिती जोडा.', 'business')
    return render_template(
        'masters/office_info_form.html',
        title='मुद्रांक जिल्हाधिकारी कार्यालयाची माहीती',
        header=header,
        form=form,
        form_action=url_for('masters.office_info'),
        info=item
    )

# --- User Master ---
@masters_bp.route('/users', methods=['GET', 'POST'])
@login_required
def users():
    form = UserForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, is_admin=bool(int(form.is_admin.data)))
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('वापरकर्ता यशस्वीरित्या जोडला.', 'success')
        return redirect(url_for('masters.users'))
    
    users = User.query.order_by(User.username.asc()).all()
    header = _master_header('User Master', 'सिस्टीम Users व Roles व्यवस्थापन.', 'manage_accounts')
    return render_template(
        'masters/user_form.html',
        title='User / Login Master',
        header=header,
        form=form,
        users=users,
        form_action=url_for('masters.users'),
        is_edit=False,
        active_id=None
    )

@masters_bp.route('/users/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_user(id):
    item = User.query.get_or_404(id)
    form = UserForm(obj=item)
    # Pre-select role
    if request.method == 'GET':
        form.is_admin.data = '1' if item.is_admin else '0'

    if form.validate_on_submit():
        item.username = form.username.data
        item.is_admin = bool(int(form.is_admin.data))
        if form.password.data:
            item.set_password(form.password.data)
        db.session.commit()
        flash('माहिती अपडेट केली.', 'success')
        return redirect(url_for('masters.users'))

    users = User.query.order_by(User.username.asc()).all()
    header = _master_header('User Master', 'सिस्टीम Users व Roles व्यवस्थापन.', 'manage_accounts')
    return render_template(
        'masters/user_form.html',
        title='User / Login Master',
        header=header,
        form=form,
        users=users,
        form_action=url_for('masters.edit_user', id=id),
        is_edit=True,
        active_id=id,
        editing_name=item.username
    )

@masters_bp.route('/users/delete/<int:id>')
@login_required
def delete_user(id):
    if id == current_user.id:
        flash('स्वतःला डिलीट करता येत नाही.', 'danger')
        return redirect(url_for('masters.users'))
        
    item = User.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('वापरकर्ता हटवला.', 'success')
    return redirect(url_for('masters.users'))
