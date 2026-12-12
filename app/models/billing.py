from datetime import datetime
from app.extensions import db


class Invoice(db.Model):
    __tablename__ = "invoices"
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"), unique=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    status = db.Column(db.String(20), default="pending")
    description = db.Column(db.String(255))
    due_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    patient = db.relationship("Patient")
    appointment = db.relationship("Appointment", back_populates="invoice")
    payments = db.relationship("Payment", back_populates="invoice", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id, "patient_id": self.patient_id, "appointment_id": self.appointment_id,
            "amount": float(self.amount), "status": self.status,
            "description": self.description,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Payment(db.Model):
    __tablename__ = "payments"
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey("invoices.id"), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    method = db.Column(db.String(30), default="cash")
    reference = db.Column(db.String(120))
    paid_at = db.Column(db.DateTime, default=datetime.utcnow)
    invoice = db.relationship("Invoice", back_populates="payments")

    def to_dict(self):
        return {
            "id": self.id, "invoice_id": self.invoice_id, "amount": float(self.amount),
            "method": self.method, "reference": self.reference,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
        }
