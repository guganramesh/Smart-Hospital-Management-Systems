from decimal import Decimal
from datetime import date
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models.billing import Invoice, Payment
from app.models.patient import Patient
from app.utils.security import role_required

billing_bp = Blueprint("billing", __name__)


@billing_bp.get("/invoices")
@jwt_required()
def list_invoices():
    patient_id = request.args.get("patient_id", type=int)
    query = Invoice.query
    if patient_id:
        query = query.filter_by(patient_id=patient_id)
    return jsonify([i.to_dict() for i in query.order_by(Invoice.id.desc()).all()])


@billing_bp.post("/invoices")
@role_required("admin", "doctor")
def create_invoice():
    data = request.get_json(silent=True) or {}
    patient = db.session.get(Patient, data.get("patient_id")) if data.get("patient_id") else None
    if not patient or data.get("amount") is None:
        return jsonify(error="Valid patient_id and amount are required"), 400
    due_date = date.fromisoformat(data["due_date"]) if data.get("due_date") else None
    invoice = Invoice(patient_id=patient.id, appointment_id=data.get("appointment_id"),
                      amount=Decimal(str(data["amount"])), description=data.get("description"),
                      due_date=due_date)
    db.session.add(invoice)
    db.session.commit()
    return jsonify(invoice.to_dict()), 201


@billing_bp.post("/payments")
@role_required("admin")
def record_payment():
    data = request.get_json(silent=True) or {}
    invoice = db.session.get(Invoice, data.get("invoice_id")) if data.get("invoice_id") else None
    if not invoice or data.get("amount") is None:
        return jsonify(error="Valid invoice_id and amount are required"), 400
    amount = Decimal(str(data["amount"]))
    payment = Payment(invoice_id=invoice.id, amount=amount,
                      method=data.get("method", "cash"), reference=data.get("reference"))
    db.session.add(payment)
    paid = sum((Decimal(str(p.amount)) for p in invoice.payments), Decimal("0")) + amount
    if paid >= Decimal(str(invoice.amount)):
        invoice.status = "paid"
    else:
        invoice.status = "partial"
    db.session.commit()
    return jsonify(payment.to_dict()), 201
