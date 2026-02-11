"""Dashboard summary API (bonus)."""
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.attendance import Attendance
from app.models.employee import Employee

router = APIRouter()


@router.get("")
def get_dashboard(db: Session = Depends(get_db)):
    """Basic dashboard: total employees, total attendance records, present days per employee."""
    total_employees = db.query(Employee).count()
    total_attendance_records = db.query(Attendance).count()
    present_count = (
        db.query(Attendance.employee_id, func.count(Attendance.id).label("present_days"))
        .filter(Attendance.status == "Present")
        .group_by(Attendance.employee_id)
        .subquery()
    )
    employees_with_present = (
        db.query(Employee)
        .outerjoin(present_count, Employee.id == present_count.c.employee_id)
        .with_entities(
            Employee.id,
            Employee.employee_id,
            Employee.full_name,
            Employee.department,
            func.coalesce(present_count.c.present_days, 0).label("present_days"),
        )
        .order_by(Employee.employee_id)
        .all()
    )
    summary = [
        {
            "id": r.id,
            "employee_id": r.employee_id,
            "full_name": r.full_name,
            "department": r.department,
            "present_days": r.present_days,
        }
        for r in employees_with_present
    ]
    return {
        "total_employees": total_employees,
        "total_attendance_records": total_attendance_records,
        "employees_summary": summary,
    }
