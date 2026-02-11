"""Attendance management API."""
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.attendance import Attendance
from app.models.employee import Employee
from app.schemas.attendance import AttendanceCreate, AttendanceResponse, AttendanceStatus

router = APIRouter()


@router.post("", response_model=AttendanceResponse, status_code=201)
def mark_attendance(attendance: AttendanceCreate, db: Session = Depends(get_db)):
    """Mark attendance for an employee on a given date. One record per employee per date."""
    employee = db.query(Employee).filter(Employee.id == attendance.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")
    existing = (
        db.query(Attendance)
        .filter(
            Attendance.employee_id == attendance.employee_id,
            Attendance.date == attendance.date,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Attendance for this employee on {attendance.date} already recorded.",
        )
    db_attendance = Attendance(
        employee_id=attendance.employee_id,
        date=attendance.date,
        status=attendance.status.value,
    )
    db.add(db_attendance)
    db.commit()
    db.refresh(db_attendance)
    return db_attendance


@router.get("", response_model=list[AttendanceResponse])
def list_attendance(
    db: Session = Depends(get_db),
    employee_id: Annotated[int | None, Query(description="Filter by employee internal ID")] = None,
    from_date: Annotated[date | None, Query(alias="from_date")] = None,
    to_date: Annotated[date | None, Query(alias="to_date")] = None,
):
    """List attendance records. Optionally filter by employee and/or date range."""
    q = db.query(Attendance).order_by(Attendance.date.desc(), Attendance.id.desc())
    if employee_id is not None:
        q = q.filter(Attendance.employee_id == employee_id)
    if from_date is not None:
        q = q.filter(Attendance.date >= from_date)
    if to_date is not None:
        q = q.filter(Attendance.date <= to_date)
    return q.all()


@router.get("/employee/{employee_id}", response_model=list[AttendanceResponse])
def get_attendance_by_employee(
    employee_id: str,
    db: Session = Depends(get_db),
    from_date: Annotated[date | None, Query(alias="from_date")] = None,
    to_date: Annotated[date | None, Query(alias="to_date")] = None,
):
    """Get attendance records for an employee (by business employee_id)."""
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")
    q = (
        db.query(Attendance)
        .filter(Attendance.employee_id == employee.id)
        .order_by(Attendance.date.desc())
    )
    if from_date is not None:
        q = q.filter(Attendance.date >= from_date)
    if to_date is not None:
        q = q.filter(Attendance.date <= to_date)
    return q.all()
