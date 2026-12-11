
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db

class Employee(db.Model):
    __tablename__ = "employees"

    # Primary key
    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Employee details
    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True
    )

    # Store hashed password, never plaintext
    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    # Employee role
    role = db.Column(
        db.String(20),
        nullable=False,
        default="Employee"
    )

    # Account status
    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    # Account creation date
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    # One employee can have many leave requests
    leave_requests = db.relationship(
        "LeaveRequest",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    # Set password securely
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    # Verify password
    def check_password(self, password):
        return check_password_hash(
            self.password_hash,
            password
        )

    def __repr__(self):
        return f"<Employee {self.email}>"
