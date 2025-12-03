from app import create_app, db
from app.models import (
    MasterBank, MasterSRO, MasterDocumentType, MasterStampType,
    MasterSection, MasterDeductionRate, OfficeInfo
)
from sqlalchemy import text
import sys

def clean_duplicates():
    app = create_app()
    with app.app_context():
        # Clean MasterBank duplicates based on bank_name
        print("Cleaning MasterBank duplicates...")
        db.session.execute(text("""
            DELETE FROM master_banks 
            WHERE id NOT IN (
                SELECT MIN(id) FROM master_banks GROUP BY bank_name
            )
        """))
        db.session.commit()
        print("MasterBank cleaned.")

        # Clean MasterSRO duplicates based on office_name
        print("Cleaning MasterSRO duplicates...")
        db.session.execute(text("""
            DELETE FROM master_sro 
            WHERE id NOT IN (
                SELECT MIN(id) FROM master_sro GROUP BY office_name
            )
        """))
        db.session.commit()
        print("MasterSRO cleaned.")

        # Clean MasterDocumentType duplicates based on document_type
        print("Cleaning MasterDocumentType duplicates...")
        db.session.execute(text("""
            DELETE FROM master_document_types 
            WHERE id NOT IN (
                SELECT MIN(id) FROM master_document_types GROUP BY document_type
            )
        """))
        db.session.commit()
        print("MasterDocumentType cleaned.")

        # Clean MasterStampType duplicates based on stamp_type
        print("Cleaning MasterStampType duplicates...")
        db.session.execute(text("""
            DELETE FROM master_stamp_types 
            WHERE id NOT IN (
                SELECT MIN(id) FROM master_stamp_types GROUP BY stamp_type
            )
        """))
        db.session.commit()
        print("MasterStampType cleaned.")

        # Clean MasterSection duplicates based on section_name
        print("Cleaning MasterSection duplicates...")
        db.session.execute(text("""
            DELETE FROM master_sections 
            WHERE id NOT IN (
                SELECT MIN(id) FROM master_sections GROUP BY section_name
            )
        """))
        db.session.commit()
        print("MasterSection cleaned.")

        # Clean MasterDeductionRate duplicates based on rate_name, rate_type, rate_value
        print("Cleaning MasterDeductionRate duplicates...")
        db.session.execute(text("""
            DELETE FROM master_deduction_rates 
            WHERE id NOT IN (
                SELECT MIN(id) FROM master_deduction_rates 
                GROUP BY rate_name, rate_type, rate_value
            )
        """))
        db.session.commit()
        print("MasterDeductionRate cleaned.")

        # Clean OfficeInfo duplicates based on office_name (keep min id if duplicates)
        print("Cleaning OfficeInfo duplicates...")
        db.session.execute(text("""
            DELETE FROM office_info 
            WHERE id NOT IN (
                SELECT MIN(id) FROM office_info GROUP BY office_name
            )
        """))
        db.session.commit()
        print("OfficeInfo cleaned.")

        print("All duplicates cleaned successfully.")

if __name__ == "__main__":
    clean_duplicates()
