from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DecimalField, SubmitField, TextAreaField
from wtforms.fields import EmailField
from wtforms.validators import DataRequired, Optional, Email

class BankForm(FlaskForm):
    bank_name = StringField('बँकेचे नाव', validators=[DataRequired()])
    submit = SubmitField('जतन करा')

class SROForm(FlaskForm):
    office_name = StringField('SRO कार्यालयाचे नाव', validators=[DataRequired()])
    submit = SubmitField('जतन करा')

class DocumentTypeForm(FlaskForm):
    document_type = StringField('दस्तऐवज प्रकार', validators=[DataRequired()])
    submit = SubmitField('जतन करा')

class StampTypeForm(FlaskForm):
    stamp_type = StringField('मुद्रांक प्रकार', validators=[DataRequired()])
    submit = SubmitField('जतन करा')

class SectionForm(FlaskForm):
    section_name = StringField('कलम क्रमांक', validators=[DataRequired()])
    section_description = TextAreaField('कलम वर्णन', validators=[Optional()])
    submit = SubmitField('जतन करा')

class DeductionRateForm(FlaskForm):
    rate_name = StringField('कपात प्रकार (उदा. २००₹ / १%)', validators=[DataRequired()])
    rate_type = SelectField('कपात गणना प्रकार', choices=[
        ('FIXED', 'Fixed Amount'),
        ('PERCENT', 'Percentage'),
        ('SLAB', 'Slab'),
        ('STAMP_PAPER', 'Stamp Paper')
    ], validators=[DataRequired()])
    rate_value = DecimalField('कपात मूल्य', validators=[DataRequired()])
    submit = SubmitField('जतन करा')

class OfficeInfoForm(FlaskForm):
    office_name = StringField('कार्यालयाचे नाव', validators=[DataRequired()])
    office_address = TextAreaField('कार्यालयाचा पत्ता', validators=[DataRequired()])
    office_email = EmailField('ई-मेल', validators=[Optional(), Email()])
    office_phone = StringField('फोन नंबर', validators=[Optional()])
    signing_officer_name = StringField('अधिकारीचे नाव', validators=[DataRequired()])
    signing_officer_designation = StringField('अधिकारीचे पदनाम', validators=[DataRequired()])
    senior_clerk_name = StringField('वरिष्ठ लिपीक', validators=[Optional()])
    junior_clerk_name = StringField('कनिष्ठ लिपीक', validators=[Optional()])
    submit = SubmitField('माहिती अपडेट करा')

class UserForm(FlaskForm):
    username = StringField('वापरकर्ता नाव (Username)', validators=[DataRequired()])
    password = StringField('पासवर्ड', validators=[Optional()]) # Optional on edit
    is_admin = SelectField('Role', choices=[('0', 'Operator'), ('1', 'Admin')], default='0')
    submit = SubmitField('जतन करा')
