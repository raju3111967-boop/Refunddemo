from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    admin = User.query.filter_by(username='Admin').first()
    if not admin:
        admin = User(username='Admin', is_admin=True)
        admin.set_password('123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created.")
    else:
        print("Admin user already exists.")
