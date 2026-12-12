from datetime import datetime, timedelta
from sqlalchemy import func
from flask import Blueprint, jsonify
from app.extensions import db
from app.models.appointment import Appointment
from app.models.patient import Patient
from app.models.billing import Invoice
from app.utils.security import role_required

reports_bp = Blueprint("reports", __name__)


@reports_bp.get("/dashboard")
@role_required("admin")
def dashboard():
    today = datetime.utcnow().date()
    return jsonify({
        "patients": Patient.query.count(),
        "appointments_today": Appointment.query.filter(
            func.date(Appointment.scheduled_at) == today
        ).count(),
        "appointments": Appointment.query.count(),
        "pending_invoices": Invoice.query.filter(Invoice.status != "paid").count(),
    })


@reports_bp.get("/daily-appointments")
@role_required("admin", "doctor")
def daily_appointments():
    today = datetime.utcnow().date()
    appointments = Appointment.query.filter(
        func.date(Appointment.scheduled_at) == today
    ).all()
    return jsonify([a.to_dict() for a in appointments])


@reports_bp.get("/revenue")
@role_required("admin")
def revenue_report():
    paid = db.session.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(
        Invoice.status == "paid"
    ).scalar()
    pending = db.session.query(func.coalesce(func.sum(Invoice.amount), 0)).filter(
        Invoice.status != "paid"
    ).scalar()
    return jsonify({"paid": float(paid), "pending": float(pending)})
