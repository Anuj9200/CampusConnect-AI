
from getpass import getpass
from werkzeug.security import generate_password_hash

from app import app
from extensions import db
from models import User


with app.app_context():

    print("=== CampusConnect-AI: Create Super Admin ===")

    login_id = input("Enter Admin Login ID: ").strip()
    full_name = input("Enter Admin Name: ").strip()

    password = getpass("Enter Admin Password: ")
    confirm_password = getpass("Confirm Admin Password: ")

    if not login_id or not full_name or not password:
        print("All fields are required.")
    elif password != confirm_password:
        print("Passwords do not match.")
    elif User.query.filter_by(login_id=login_id).first():
        print("This Login ID already exists.")
    else:
        admin = User(
            login_id=login_id,
            full_name=full_name,
            password_hash=generate_password_hash(password),
            role="admin",
            admin_level="super_admin",
            is_active=True,
            must_change_password=False
        )

        db.session.add(admin)
        db.session.commit()

        print("Super Admin created successfully!")
