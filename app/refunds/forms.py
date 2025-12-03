from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, IntegerField, DecimalField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Optional

class RefundCaseForm(FlaskForm):
    # Section A - Party Details (पक्षकार माहिती)
    case_number = StringField('केस क्रमांक', validators=[Optional()])
    party_name = StringField('पक्षकाराचे नाव', validators=[DataRequired()])
    party_address = TextAreaField('पत्ता', validators=[DataRequired()])
    bank_id = SelectField('बँक', coerce=int, validators=[DataRequired()])
    bank_account_number = StringField('खाते क्रमांक', validators=[DataRequired()])
    bank_ifsc = StringField('IFSC कोड', validators=[DataRequired()])
    mobile_number = StringField('मोबाईल नंबर', validators=[DataRequired()])
    
    # Section B - Stamp Information (स्टॅम्प माहिती)
    stamp_purchase_date = DateField('मुद्रांक खरेदी दिनांक', format='%Y-%m-%d', validators=[DataRequired()])
    sro_id = SelectField('SRO कार्यालय', coerce=int, validators=[DataRequired()])
    document_type_id = SelectField('दस्तऐवज प्रकार', coerce=int, validators=[DataRequired()])
    stamp_type_id = SelectField('मुद्रांक प्रकार', coerce=int, validators=[DataRequired()])
    
    stamp_cin = StringField('CIN क्रमांक', validators=[Optional()])
    stamp_grn = StringField('GRN क्रमांक', validators=[Optional()])
    stamp_scroll = StringField('Scroll क्रमांक', validators=[Optional()])
    stamp_cin_grn_scroll_date = DateField('CIN/GRN/Scroll दिनांक', format='%Y-%m-%d', validators=[Optional()])
    
    online_application_date = DateField('ऑनलाइन अर्ज दिनांक', format='%Y-%m-%d', validators=[DataRequired()])
    online_application_number = StringField('ऑनलाइन अर्ज क्रमांक', validators=[DataRequired()])
    physical_submission_date = DateField('भौतिक अर्ज सादर दिनांक', format='%Y-%m-%d', validators=[DataRequired()])
    
    refund_reason = TextAreaField('परतावा कारण', validators=[DataRequired()])
    section_id = SelectField('कलम', coerce=int, validators=[DataRequired()])
    
    total_pieces = IntegerField('एकूण तुकडे', validators=[DataRequired()])
    deduction_rate_id = SelectField('कपात दर', coerce=int, validators=[DataRequired()])
    
    stamp_amount = DecimalField('मुद्रांक रक्कम', validators=[DataRequired()])
    registration_fee = DecimalField('नोंदणी फी', validators=[DataRequired()])
    total_amount = DecimalField('एकूण रक्कम', validators=[Optional()])
    deduction_amount = DecimalField('कपात रक्कम', validators=[Optional()])
    stamp_refund_amount = DecimalField('मुद्रांक परतावा', validators=[Optional()])
    registration_fee_refund = DecimalField('नोंदणी फी परतावा', validators=[Optional()])
    total_refund_amount = DecimalField('एकूण परतावा', validators=[Optional()])
    
    # Section C - Documents Checklist (कागदपत्रे)
    doc_gazette_31072024 = BooleanField('राजपत्र दि. 31/07/2024')
    doc_circular_13072011 = BooleanField('परिपत्रक दि. 13/07/2011')
    doc_gr_24072013 = BooleanField('शासन निर्णय दि. 24/07/2013')
    doc_stamp_genuineness = BooleanField('मुद्रांक खरेपणाचे प्रमाणपत्र')
    doc_treasury_certificate = BooleanField('खजिना प्रमाणपत्र')
    doc_affidavit = BooleanField('प्रतिज्ञापत्र')
    doc_statement = BooleanField('विधान')
    doc_executed = BooleanField('अंमलबजावणी केलेले')
    doc_unregistered = BooleanField('नोंदणी नसलेले')
    
    # Section D - Office Processing (कार्यालय प्रक्रिया)
    deface_number = StringField('Deface क्रमांक', validators=[Optional()])
    deface_date = DateField('Deface दिनांक', format='%Y-%m-%d', validators=[Optional()])
    deface_amount = DecimalField('डिफेस रक्कम', validators=[Optional()])
    scrutiny_date = DateField('छाननी दिनांक', format='%Y-%m-%d', validators=[Optional()])
    stamp_remark_submission_date = DateField('मुद्रांक टिप्पणी सादर दिनांक', format='%Y-%m-%d', validators=[Optional()])
    stamp_order_date = DateField('मुद्रांक आदेश दिनांक', format='%Y-%m-%d', validators=[Optional()])
    registration_fee_order_date = DateField('नोंदणी फी आदेश दिनांक', format='%Y-%m-%d', validators=[Optional()])
    
    submit = SubmitField('जतन करा')
