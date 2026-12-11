
from datetime import datetime, timezone
from sqlalchemy import CheckConstraint
from ..extensions import db

class LeaveRequest(db.Model):
    __tablename__ = "leave_requests"

    # Primary key
    id = db.Column(db.Integer,primary_key=True)

    # Foreign key referencing Employee table
    employee_id = db.Column(db.Integer, db.ForeignKey("employees.id"),nullable=False, index=True )

    # Type of leave
    leave_type = db.Column(
        db.String(50),
        nullable=False
    )

    # Leave dates
    start_date = db.Column(
        db.Date,
        nullable=False
    )

    end_date = db.Column(
        db.Date,
        nullable=False
    )

    # Reason for leave
    reason = db.Column(
        db.Text,
        nullable=False
    )

    # Request status
    status = db.Column(
        db.String(20),
        nullable=False,
        default="Pending"
    )

    # Administrator's comment
    admin_comment = db.Column(
        db.Text,
        nullable=True
    )

    # Request creation date
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    # Database constraints
    __table_args__ = (

        CheckConstraint(
            "end_date >= start_date",
            name="check_valid_leave_dates"
        ),

        CheckConstraint(
            "status IN ('Pending', 'Approved', 'Rejected')",
            name="check_valid_leave_status"
        ),

    )

    # Relationship with Employee
    employee = db.relationship(
        "Employee",
        back_populates="leave_requests"
    )

    def __repr__(self):
        return f"<LeaveRequest {self.id} - {self.status}>"
