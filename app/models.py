from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class MasterBank(db.Model):
    __tablename__ = 'master_banks'
    id = db.Column(db.Integer, primary_key=True)
    bank_name = db.Column(db.String(100), nullable=False)

class MasterSRO(db.Model):
    __tablename__ = 'master_sro'
    id = db.Column(db.Integer, primary_key=True)
    office_name = db.Column(db.String(100), nullable=False)

class MasterDocumentType(db.Model):
    __tablename__ = 'master_document_types'
    id = db.Column(db.Integer, primary_key=True)
    document_type = db.Column(db.String(100), nullable=False)

class MasterStampType(db.Model):
    __tablename__ = 'master_stamp_types'
    id = db.Column(db.Integer, primary_key=True)
    stamp_type = db.Column(db.String(100), nullable=False)

class MasterSection(db.Model):
    __tablename__ = 'master_sections'
    id = db.Column(db.Integer, primary_key=True)
    section_name = db.Column(db.String(50), nullable=False)
    section_description = db.Column(db.Text)

class MasterDeductionRate(db.Model):
    __tablename__ = 'master_deduction_rates'
    id = db.Column(db.Integer, primary_key=True)
    rate_name = db.Column(db.String(100), nullable=False)
    rate_type = db.Column(db.Enum('FIXED', 'PERCENT', 'SLAB', 'STAMP_PAPER', name='rate_types'), nullable=False)
    rate_value = db.Column(db.Numeric(10, 2), nullable=False)

class OfficeInfo(db.Model):
    __tablename__ = 'office_info'
    id = db.Column(db.Integer, primary_key=True)
    office_name = db.Column(db.String(100))
    office_address = db.Column(db.String(255))
    office_email = db.Column(db.String(100))
    office_phone = db.Column(db.String(20))
    signing_officer_name = db.Column(db.String(100))
    signing_officer_designation = db.Column(db.String(100))
    senior_clerk_name = db.Column(db.String(100))
    junior_clerk_name = db.Column(db.String(100))

class RefundCase(db.Model):
    __tablename__ = 'refund_cases'
    id = db.Column(db.Integer, primary_key=True)
    case_number = db.Column(db.String(50), unique=True)
    party_name = db.Column(db.String(100), nullable=False)
    party_address = db.Column(db.Text)
    
    bank_id = db.Column(db.Integer, db.ForeignKey('master_banks.id'))
    bank_account_number = db.Column(db.String(50))
    bank_ifsc = db.Column(db.String(20))
    mobile_number = db.Column(db.String(15))
    
    stamp_purchase_date = db.Column(db.Date)
    sro_id = db.Column(db.Integer, db.ForeignKey('master_sro.id'))
    document_type_id = db.Column(db.Integer, db.ForeignKey('master_document_types.id'))
    stamp_type_id = db.Column(db.Integer, db.ForeignKey('master_stamp_types.id'))
    
    stamp_cin = db.Column(db.String(50))
    stamp_grn = db.Column(db.String(50))
    stamp_scroll = db.Column(db.String(50))
    stamp_cin_grn_scroll_date = db.Column(db.Date)
    
    online_application_date = db.Column(db.Date)
    online_application_number = db.Column(db.String(50))
    physical_submission_date = db.Column(db.Date)
    
    refund_reason = db.Column(db.Text)
    section_id = db.Column(db.Integer, db.ForeignKey('master_sections.id'))
    
    total_pieces = db.Column(db.Integer)
    deduction_rate_id = db.Column(db.Integer, db.ForeignKey('master_deduction_rates.id'))
    
    stamp_amount = db.Column(db.Numeric(15, 2))
    registration_fee = db.Column(db.Numeric(15, 2))
    total_amount = db.Column(db.Numeric(15, 2))
    deduction_amount = db.Column(db.Numeric(15, 2))
    stamp_refund_amount = db.Column(db.Numeric(15, 2))
    registration_fee_refund = db.Column(db.Numeric(15, 2))
    total_refund_amount = db.Column(db.Numeric(15, 2))
    
    # Checklist / Boolean flags
    doc_gazette_31072024 = db.Column(db.Boolean, default=False)
    doc_circular_13072011 = db.Column(db.Boolean, default=False)
    doc_gr_24072013 = db.Column(db.Boolean, default=False)
    doc_stamp_genuineness = db.Column(db.Boolean, default=False)
    doc_treasury_certificate = db.Column(db.Boolean, default=False)
    doc_affidavit = db.Column(db.Boolean, default=False)
    doc_statement = db.Column(db.Boolean, default=False)
    doc_executed = db.Column(db.Boolean, default=False)
    doc_unregistered = db.Column(db.Boolean, default=False)
    
    deface_number = db.Column(db.String(50))
    deface_date = db.Column(db.Date)
    deface_amount = db.Column(db.Numeric(15, 2))
    scrutiny_date = db.Column(db.Date)
    stamp_remark_submission_date = db.Column(db.Date)
    stamp_order_date = db.Column(db.Date)
    registration_fee_order_date = db.Column(db.Date)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    bank = db.relationship('MasterBank', backref='refund_cases')
    sro = db.relationship('MasterSRO', backref='refund_cases')
    document_type = db.relationship('MasterDocumentType', backref='refund_cases')
    stamp_type = db.relationship('MasterStampType', backref='refund_cases')
    section = db.relationship('MasterSection', backref='refund_cases')
    deduction_rate = db.relationship('MasterDeductionRate', backref='refund_cases')
