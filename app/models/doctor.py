from datetime import datetime
from app.extensions import db


class Doctor(db.Model):
    __tablename__ = "doctors"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    specialization = db.Column(db.String(120), nullable=False)
    qualification = db.Column(db.String(120))
    experience_years = db.Column(db.Integer, default=0)
    consultation_fee = db.Column(db.Numeric(10, 2), default=0)
    availability = db.Column(db.JSON, default=dict)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="doctor")
    appointments = db.relationship("Appointment", back_populates="doctor")

    def to_dict(self):
        return {
            "id": self.id, "user_id": self.user_id, "name": self.user.name if self.user else None,
            "email": self.user.email if self.user else None,
            "specialization": self.specialization, "qualification": self.qualification,
            "experience_years": self.experience_years,
            "consultation_fee": float(self.consultation_fee or 0),
            "availability": self.availability or {}, "is_available": self.is_available,
        }
