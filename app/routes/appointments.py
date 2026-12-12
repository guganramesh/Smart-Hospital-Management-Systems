from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.appointment import Appointment
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.user import User
from app.services.notifications import NotificationService

appointments_bp = Blueprint("appointments", __name__)


@appointments_bp.get("")
@jwt_required()
def list_appointments():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)
    query = Appointment.query
    if user.role == "patient" and user.patient:
        query = query.filter_by(patient_id=user.patient.id)
    elif user.role == "doctor" and user.doctor:
        query = query.filter_by(doctor_id=user.doctor.id)
    status = request.args.get("status")
    if status:
        query = query.filter_by(status=status)
    return jsonify([a.to_dict() for a in query.order_by(Appointment.scheduled_at.desc()).all()])


@appointments_bp.post("")
@jwt_required()
def create_appointment():
    data = request.get_json(silent=True) or {}
    if not data.get("patient_id") or not data.get("doctor_id") or not data.get("scheduled_at"):
        return jsonify(error="patient_id, doctor_id and scheduled_at are required"), 400
    patient = db.session.get(Patient, int(data["patient_id"]))
    doctor = db.session.get(Doctor, int(data["doctor_id"]))
    if not patient or not doctor:
        return jsonify(error="Patient or doctor not found"), 404
    try:
        scheduled_at = datetime.fromisoformat(data["scheduled_at"].replace("Z", "+00:00"))
    except ValueError:
        return jsonify(error="scheduled_at must be an ISO-8601 date"), 400
    appointment = Appointment(patient_id=patient.id, doctor_id=doctor.id,
                              scheduled_at=scheduled_at, reason=data.get("reason"),
                              status="scheduled")
    db.session.add(appointment)
    db.session.commit()
    NotificationService.create(patient.user_id, "Appointment booked",
                               f"Appointment with Dr. {doctor.user.name} at {scheduled_at.isoformat()}")
    return jsonify(appointment.to_dict()), 201


@appointments_bp.patch("/<int:appointment_id>")
@jwt_required()
def update_appointment(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        return jsonify(error="Appointment not found"), 404
    data = request.get_json(silent=True) or {}
    if data.get("status") in ("scheduled", "confirmed", "completed", "cancelled", "no_show"):
        appointment.status = data["status"]
    if "reason" in data:
        appointment.reason = data["reason"]
    if "notes" in data:
        appointment.notes = data["notes"]
    db.session.commit()
    return jsonify(appointment.to_dict())


@appointments_bp.post("/<int:appointment_id>/cancel")
@jwt_required()
def cancel_appointment(appointment_id):
    appointment = db.session.get(Appointment, appointment_id)
    if not appointment:
        return jsonify(error="Appointment not found"), 404
    appointment.status = "cancelled"
    db.session.commit()
    return jsonify(message="Appointment cancelled", appointment=appointment.to_dict())
