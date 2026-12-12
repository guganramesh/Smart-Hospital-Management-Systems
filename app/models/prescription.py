from datetime import datetime
from app.extensions import db


class Prescription(db.Model):
    __tablename__ = "prescriptions"
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"), unique=True, nullable=False)
    diagnosis = db.Column(db.Text)
    medicines = db.Column(db.JSON, default=list)
    notes = db.Column(db.Text)
    follow_up = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    appointment = db.relationship("Appointment", back_populates="prescription")

    def to_dict(self):
        return {
            "id": self.id, "appointment_id": self.appointment_id,
            "diagnosis": self.diagnosis, "medicines": self.medicines or [],
            "notes": self.notes, "follow_up": self.follow_up.isoformat() if self.follow_up else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
