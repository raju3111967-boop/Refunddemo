from flask_wtf import FlaskForm
from wtforms import SelectField, DateField, SubmitField, StringField, DecimalField
from wtforms.validators import DataRequired, Optional
from datetime import datetime

class ReportFilterForm(FlaskForm):
    report_type = SelectField('अहवाल प्रकार', choices=[
        ('date_range', 'दिनांक ते दिनांक अहवाल'),
        ('month_wise', 'महिना निहाय अहवाल'),
        ('year_wise', 'वर्ष निहाय अहवाल'),
        ('office_wise', 'कार्यालय निहाय अहवाल'),
        ('stamp_wise', 'मुद्रांक प्रकारानुसार अहवाल'),
        ('custom_search', 'तपशीलवार शोध अहवाल')
    ], validators=[DataRequired()])
    
    from_date = DateField('पासून', format='%Y-%m-%d', validators=[Optional()])
    to_date = DateField('पर्यंत', format='%Y-%m-%d', validators=[Optional()])
    
    month = SelectField('महिना', choices=[
        ('1', 'जानेवारी'), ('2', 'फेब्रुवारी'), ('3', 'मार्च'), ('4', 'एप्रिल'),
        ('5', 'मे'), ('6', 'जून'), ('7', 'जुलै'), ('8', 'ऑगस्ट'),
        ('9', 'सप्टेंबर'), ('10', 'ऑक्टोबर'), ('11', 'नोव्हेंबर'), ('12', 'डिसेंबर')
    ], validators=[Optional()])
    
    year = SelectField('वर्ष', choices=[], validators=[Optional()])
    
    sro_id = SelectField('कार्यालय (SRO)', coerce=int, validators=[Optional()])
    stamp_type_id = SelectField('मुद्रांक प्रकार', coerce=int, validators=[Optional()])
    
    # Custom Search Fields
    case_number = StringField('केस क्रमांक', validators=[Optional()])
    party_name = StringField('पक्षकाराचे नाव', validators=[Optional()])
    bank_id = SelectField('बँक', coerce=int, validators=[Optional()])
    document_type_id = SelectField('दस्तऐवज प्रकार', coerce=int, validators=[Optional()])
    section_id = SelectField('कलम', coerce=int, validators=[Optional()])
    min_amount = DecimalField('किमान रक्कम', validators=[Optional()])
    max_amount = DecimalField('कमाल रक्कम', validators=[Optional()])
    
    submit = SubmitField('अहवाल पहा')

    def __init__(self, *args, **kwargs):
        super(ReportFilterForm, self).__init__(*args, **kwargs)
        current_year = datetime.now().year
        self.year.choices = [(str(y), str(y)) for y in range(current_year - 5, current_year + 6)]
