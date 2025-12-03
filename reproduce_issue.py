from app import create_app, db
from app.models import User, OfficeInfo

# Create app with testing config to disable CSRF
class TestConfig:
    SECRET_KEY = 'dev'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///refund.db' # Use the actual DB or a test one?
    # Better to use the actual config but override CSRF
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False

app = create_app()
app.config['WTF_CSRF_ENABLED'] = False

with app.app_context():
    # Create tables (if using test db, but here we use existing app structure)
    # db.create_all() 
    
    # Create test user if not exists
    if not User.query.filter_by(username='testuser').first():
        user = User(username='testuser')
        user.set_password('password')
        db.session.add(user)
        db.session.commit()

    # Test client
    client = app.test_client()
    
    # Login
    print("Attempting login...")
    response = client.post('/auth/login', data={'username': 'testuser', 'password': 'password'}, follow_redirects=True)
    print(f"Login Response Status: {response.status_code}")
    if b'Invalid username or password' in response.data:
        print("Login Failed: Invalid credentials")
    elif b'Logout' in response.data or b'Welcome' in response.data:
        print("Login Successful")
    else:
        print("Login status unclear")
        # print(response.data.decode('utf-8')[:500])

    # Access office-info
    print("Accessing /masters/office-info...")
    response = client.get('/masters/office-info', follow_redirects=True)
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        if b'Office Identity' in response.data:
            print("Content found: Office Identity")
        elif b'Login' in response.data:
             print("Redirected to Login Page (Access Denied?)")
        else:
            print("Content NOT found: Office Identity")
            print(response.data.decode('utf-8')[:500]) # Print first 500 chars
    else:
        print("Failed to load page.")
        print(response.data.decode('utf-8'))
