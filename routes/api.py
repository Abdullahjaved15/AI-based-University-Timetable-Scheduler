from flask import Blueprint, request, jsonify
from flask_login import login_required

from services.timetable_service import generate_timetable_for_batch
from utils.auth import require_admin
from models.academic import Department, Program, Batch


api_bp = Blueprint("api", __name__)


@api_bp.route("/generate-timetable", methods=["POST"])
@login_required
def generate_timetable():
    require_admin()
    data = request.get_json() or {}
    batch_id = data.get("batch_id")

    if not batch_id:
        return jsonify({"error": "batch_id is required"}), 400

    result = generate_timetable_for_batch(batch_id=batch_id)
    return jsonify(result), 200


@api_bp.route("/departments/<int:department_id>/programs", methods=["GET"])
@login_required
def get_programs_for_department(department_id: int):
    require_admin()
    dept = Department.query.get(department_id)
    if not dept:
        return jsonify({"error": "Department not found"}), 404
    programs = Program.query.filter_by(department_id=dept.id).all()
    return jsonify([
        {
            "id": p.id,
            "name": p.name,
            "code": p.code,
        }
        for p in programs
    ])


@api_bp.route("/programs/<int:program_id>/batches", methods=["GET"])
@login_required
def get_batches_for_program(program_id: int):
    require_admin()
    program = Program.query.get(program_id)
    if not program:
        return jsonify({"error": "Program not found"}), 404
    batches = Batch.query.filter_by(program_id=program.id).all()
    return jsonify([
        {
            "id": b.id,
            "name": b.name,
            "year": b.year,
        }
        for b in batches
    ])
