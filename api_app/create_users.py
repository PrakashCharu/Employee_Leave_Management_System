
from getpass import getpass
from app import create_app
from app.extensions import db
from app.models import Employee

app = create_app()

def create_user(role):

    print(f"\nCreate {role} Account")

    full_name = input("Enter full name: ").strip()
    email = input("Enter email: ").strip().lower()

    if not full_name or not email:
        print("Name and email are required.")
        return

    existing_user = Employee.query.filter_by(
        email=email
    ).first()

    if existing_user:
        print("An account with this email already exists.")
        return

    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    employee = Employee(
        full_name=full_name,
        email=email,
        role=role,
        is_active=True
    )

    employee.set_password(password)

    db.session.add(employee)
    db.session.commit()

    print(f"{role} account created successfully.")


with app.app_context():

    print("Employee Leave Management System")
    print("--------------------------------")

    create_user("Admin")
    create_user("Employee")
