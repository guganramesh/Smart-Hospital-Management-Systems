from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.patient import Patient
from app.utils.security import role_required

patients_bp = Blueprint("patients", __name__)


@patients_bp.get("")
@role_required("admin", "doctor")
def list_patients():
    return jsonify([p.to_dict() for p in Patient.query.order_by(Patient.id.desc()).all()])


@patients_bp.get("/me")
@jwt_required()
def get_current_patient():
    user_id = int(get_jwt_identity())
    patient = Patient.query.filter_by(user_id=user_id).first()
    if not patient:
        return jsonify(error="Patient profile not found"), 404
    return jsonify(patient.to_dict())


@patients_bp.get("/<int:patient_id>")
@jwt_required()
def get_patient(patient_id):
    patient = db.session.get(Patient, patient_id)
    if not patient:
        return jsonify(error="Patient not found"), 404
    return jsonify(patient.to_dict())


@patients_bp.put("/<int:patient_id>")
@jwt_required()
def update_patient(patient_id):
    patient = db.session.get(Patient, patient_id)
    if not patient:
        return jsonify(error="Patient not found"), 404
    data = request.get_json(silent=True) or {}
    for field in ("phone", "gender", "address", "medical_history", "emergency_contact"):
        if field in data:
            setattr(patient, field, data[field])
    if data.get("date_of_birth"):
        patient.date_of_birth = date.fromisoformat(data["date_of_birth"])
    if data.get("name") and patient.user:
        patient.user.name = data["name"]
    db.session.commit()
    return jsonify(patient.to_dict())
