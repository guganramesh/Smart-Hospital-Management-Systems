from datetime import datetime
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.laboratory import LabTest
from app.models.patient import Patient
from app.utils.security import role_required

laboratory_bp = Blueprint("laboratory", __name__)


@laboratory_bp.get("/tests")
@role_required("admin", "lab_technician", "doctor")
def list_tests():
    return jsonify([t.to_dict() for t in LabTest.query.order_by(LabTest.id.desc()).all()])


@laboratory_bp.post("/tests")
@role_required("admin", "doctor")
def request_test():
    data = request.get_json(silent=True) or {}
    patient = db.session.get(Patient, data.get("patient_id")) if data.get("patient_id") else None
    if not patient or not data.get("test_name"):
        return jsonify(error="Valid patient_id and test_name are required"), 400
    test = LabTest(patient_id=patient.id, appointment_id=data.get("appointment_id"),
                   test_name=data["test_name"])
    db.session.add(test)
    db.session.commit()
    return jsonify(test.to_dict()), 201


@laboratory_bp.patch("/tests/<int:test_id>")
@role_required("admin", "lab_technician")
def update_test(test_id):
    test = db.session.get(LabTest, test_id)
    if not test:
        return jsonify(error="Lab test not found"), 404
    data = request.get_json(silent=True) or {}
    test.result = data.get("result", test.result)
    test.report_path = data.get("report_path", test.report_path)
    test.status = data.get("status", "completed")
    test.completed_at = datetime.utcnow()
    db.session.commit()
    return jsonify(test.to_dict())
