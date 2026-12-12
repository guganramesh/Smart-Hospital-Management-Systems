from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.extensions import db
from app.models.user import User
from app.models.patient import Patient
from app.models.doctor import Doctor

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    required = ("name", "email", "password")
    if any(not data.get(field) for field in required):
        return jsonify(error="name, email and password are required"), 400
    if len(data["password"]) < 8:
        return jsonify(error="Password must be at least 8 characters"), 400
    if User.query.filter_by(email=data["email"].lower()).first():
        return jsonify(error="Email already registered"), 409
    role = data.get("role", "patient").lower()
    if role not in ("patient", "doctor", "admin", "pharmacist", "lab_technician"):
        role = "patient"
    user = User(name=data["name"].strip(), email=data["email"].lower(), role=role)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.flush()
    if role == "patient":
        db.session.add(Patient(user_id=user.id, phone=data.get("phone"),
                               medical_history=data.get("medical_history")))
    elif role == "doctor":
        db.session.add(Doctor(user_id=user.id,
                              specialization=data.get("specialization", "General Medicine")))
    db.session.commit()
    return jsonify(message="Registration successful", user=user.to_dict()), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    if not data.get("email") or not data.get("password"):
        return jsonify(error="Email and password are required"), 400
    user = User.query.filter_by(email=data["email"].lower()).first()
    if not user or not user.is_active or not user.check_password(data["password"]):
        return jsonify(error="Invalid credentials"), 401
    token = create_access_token(identity=str(user.id),
                                additional_claims={"role": user.role, "email": user.email})
    return jsonify(access_token=token, user=user.to_dict())


@auth_bp.post("/logout")
@jwt_required()
def logout():
    return jsonify(message="Logout successful")


@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    return jsonify(user=user.to_dict() if user else None)
