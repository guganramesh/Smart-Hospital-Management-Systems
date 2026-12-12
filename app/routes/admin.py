from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.user import User
from app.utils.security import role_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.get("/users")
@role_required("admin")
def list_users():
    role = request.args.get("role")
    query = User.query
    if role:
        query = query.filter_by(role=role)
    return jsonify([u.to_dict() for u in query.order_by(User.id.desc()).all()])


@admin_bp.patch("/users/<int:user_id>")
@role_required("admin")
def update_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify(error="User not found"), 404
    data = request.get_json(silent=True) or {}
    if "role" in data:
        user.role = data["role"]
    if "is_active" in data:
        user.is_active = bool(data["is_active"])
    db.session.commit()
    return jsonify(user.to_dict())
