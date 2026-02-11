"""Attendance Pydantic schemas."""
from datetime import date
from enum import Enum
from pydantic import BaseModel, Field

from app.schemas.employee import EmployeeResponse


class AttendanceStatus(str, Enum):
    present = "Present"
    absent = "Absent"


class AttendanceCreate(BaseModel):
    employee_id: int = Field(..., description="Internal employee ID (from employees table)")
    date: date
    status: AttendanceStatus


class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    date: date
    status: str

    class Config:
        from_attributes = True


class AttendanceWithEmployeeResponse(AttendanceResponse):
    employee: EmployeeResponse | None = None
