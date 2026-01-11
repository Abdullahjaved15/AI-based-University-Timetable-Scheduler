from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def export_to_pdf(schedules, semester):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    y = height - 50
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, f"Timetable - Semester {semester}")
    y -= 30

    pdf.setFont("Helvetica", 10)
    headers = ["Course Code", "Course Name", "Day", "Time", "Room", "Faculty"]
    pdf.drawString(50, y, " | ".join(headers))
    y -= 20

    for schedule in schedules:
        time_str = f"{schedule.time_slot.start_time.strftime('%H:%M')} - {schedule.time_slot.end_time.strftime('%H:%M')}"
        row = [
            schedule.course.code,
            schedule.course.name,
            schedule.time_slot.day,
            time_str,
            schedule.room.name,
            schedule.faculty.name,
        ]

        # Wrap long course names crudely
        line = " | ".join(row)
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y, line[:110])
        y -= 16

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return buffer

