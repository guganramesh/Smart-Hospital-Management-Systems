from datetime import datetime
from app.extensions import db


class Appointment(db.Model):
    __tablename__ = "appointments"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    scheduled_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="scheduled")
    reason = db.Column(db.String(255))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship("Patient", back_populates="appointments")
    doctor = db.relationship("Doctor", back_populates="appointments")
    prescription = db.relationship("Prescription", back_populates="appointment", uselist=False)
    invoice = db.relationship("Invoice", back_populates="appointment", uselist=False)
    lab_tests = db.relationship("LabTest", back_populates="appointment")

    def to_dict(self):
        return {
            "id": self.id, "patient_id": self.patient_id, "doctor_id": self.doctor_id,
            "patient_name": self.patient.user.name if self.patient else None,
            "doctor_name": self.doctor.user.name if self.doctor else None,
            "scheduled_at": self.scheduled_at.isoformat(),
            "status": self.status, "reason": self.reason, "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
