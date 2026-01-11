from flask import Blueprint, send_file, request

from utils.pdf_generator import (
    generate_section_timetable_pdf,
    generate_teacher_report_pdf,
    generate_room_report_pdf,
)


export_bp = Blueprint("export", __name__)


@export_bp.route("/timetable/pdf")
def export_timetable_pdf():
    section_id = request.args.get("section_id", type=int)
    if not section_id:
        return {"error": "section_id required"}, 400

    pdf_path = generate_section_timetable_pdf(section_id)
    return send_file(pdf_path, as_attachment=True)


@export_bp.route("/teacher_report/pdf")
def export_teacher_report_pdf():
    """Export a simple teacher schedule report PDF (text-based placeholder)."""
    pdf_path = generate_teacher_report_pdf()
    return send_file(pdf_path, as_attachment=True)


@export_bp.route("/room_report/pdf")
def export_room_report_pdf():
    """Export a simple room utilization report PDF (text-based placeholder)."""
    pdf_path = generate_room_report_pdf()
    return send_file(pdf_path, as_attachment=True)
