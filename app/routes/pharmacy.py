from datetime import date
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.pharmacy import Medicine
from app.utils.security import role_required

pharmacy_bp = Blueprint("pharmacy", __name__)


@pharmacy_bp.get("/medicines")
def list_medicines():
    return jsonify([m.to_dict() for m in Medicine.query.order_by(Medicine.name).all()])


@pharmacy_bp.post("/medicines")
@role_required("admin", "pharmacist")
def create_medicine():
    data = request.get_json(silent=True) or {}
    if not data.get("name") or data.get("unit_price") is None:
        return jsonify(error="name and unit_price are required"), 400
    expiry = date.fromisoformat(data["expiry_date"]) if data.get("expiry_date") else None
    medicine = Medicine(name=data["name"], category=data.get("category"),
                        manufacturer=data.get("manufacturer"), batch_number=data.get("batch_number"),
                        unit_price=data["unit_price"], stock_quantity=data.get("stock_quantity", 0),
                        expiry_date=expiry)
    db.session.add(medicine)
    db.session.commit()
    return jsonify(medicine.to_dict()), 201


@pharmacy_bp.patch("/medicines/<int:medicine_id>/stock")
@role_required("admin", "pharmacist")
def adjust_stock(medicine_id):
    medicine = db.session.get(Medicine, medicine_id)
    if not medicine:
        return jsonify(error="Medicine not found"), 404
    data = request.get_json(silent=True) or {}
    if "quantity" not in data:
        return jsonify(error="quantity is required"), 400
    quantity = int(data["quantity"])
    if medicine.stock_quantity + quantity < 0:
        return jsonify(error="Insufficient stock"), 400
    medicine.stock_quantity += quantity
    db.session.commit()
    return jsonify(medicine.to_dict())
