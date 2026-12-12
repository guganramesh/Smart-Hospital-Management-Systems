from datetime import datetime
from app.extensions import db


class LabTest(db.Model):
    __tablename__ = "lab_tests"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"))
    test_name = db.Column(db.String(120), nullable=False)
    status = db.Column(db.String(20), default="requested")
    result = db.Column(db.Text)
    report_path = db.Column(db.String(255))
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    patient = db.relationship("Patient")
    appointment = db.relationship("Appointment", back_populates="lab_tests")

    def to_dict(self):
        return {
            "id": self.id, "patient_id": self.patient_id, "appointment_id": self.appointment_id,
            "test_name": self.test_name, "status": self.status, "result": self.result,
            "report_path": self.report_path,
            "requested_at": self.requested_at.isoformat() if self.requested_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }
