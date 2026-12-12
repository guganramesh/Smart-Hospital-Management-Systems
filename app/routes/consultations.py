from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.appointment import Appointment
from app.models.prescription import Prescription
from app.utils.security import role_required

consultations_bp = Blueprint("consultations", __name__)


@consultations_bp.post("")
@role_required("doctor", "admin")
def create_consultation():
    data = request.get_json(silent=True) or {}
    appointment_id = data.get("appointment_id")
    appointment = db.session.get(Appointment, appointment_id) if appointment_id else None
    if not appointment:
        return jsonify(error="Appointment not found"), 404
    if appointment.prescription:
        return jsonify(error="Consultation already exists"), 409
    follow_up = date.fromisoformat(data["follow_up"]) if data.get("follow_up") else None
    prescription = Prescription(appointment_id=appointment.id,
                                diagnosis=data.get("diagnosis"),
                                medicines=data.get("medicines", []),
                                notes=data.get("notes"), follow_up=follow_up)
    appointment.status = "completed"
    db.session.add(prescription)
    db.session.commit()
    return jsonify(prescription.to_dict()), 201


@consultations_bp.get("/appointment/<int:appointment_id>")
@jwt_required()
def get_consultation(appointment_id):
    prescription = Prescription.query.filter_by(appointment_id=appointment_id).first()
    if not prescription:
        return jsonify(error="Consultation not found"), 404
    return jsonify(prescription.to_dict())
