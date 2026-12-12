from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.doctor import Doctor
from app.utils.security import role_required

doctors_bp = Blueprint("doctors", __name__)


@doctors_bp.get("")
def list_doctors():
    specialization = request.args.get("specialization")
    query = Doctor.query
    if specialization:
        query = query.filter(Doctor.specialization.ilike(f"%{specialization}%"))
    return jsonify([d.to_dict() for d in query.all()])


@doctors_bp.get("/<int:doctor_id>")
def get_doctor(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        return jsonify(error="Doctor not found"), 404
    return jsonify(doctor.to_dict())


@doctors_bp.put("/<int:doctor_id>")
@role_required("admin", "doctor")
def update_doctor(doctor_id):
    doctor = db.session.get(Doctor, doctor_id)
    if not doctor:
        return jsonify(error="Doctor not found"), 404
    data = request.get_json(silent=True) or {}
    for field in ("specialization", "qualification", "experience_years",
                  "consultation_fee", "availability", "is_available"):
        if field in data:
            setattr(doctor, field, data[field])
    db.session.commit()
    return jsonify(doctor.to_dict())
