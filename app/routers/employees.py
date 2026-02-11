"""Employee management API."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeResponse

router = APIRouter()


@router.post("", response_model=EmployeeResponse, status_code=201)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    """Add a new employee. Employee ID and email must be unique."""
    existing_by_id = db.query(Employee).filter(Employee.employee_id == employee.employee_id).first()
    if existing_by_id:
        raise HTTPException(
            status_code=400,
            detail=f"Employee with ID '{employee.employee_id}' already exists.",
        )
    existing_by_email = db.query(Employee).filter(Employee.email == employee.email).first()
    if existing_by_email:
        raise HTTPException(
            status_code=400,
            detail=f"Employee with email '{employee.email}' already exists.",
        )
    db_employee = Employee(
        employee_id=employee.employee_id,
        full_name=employee.full_name,
        email=employee.email,
        department=employee.department,
    )
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee


@router.get("", response_model=list[EmployeeResponse])
def list_employees(db: Session = Depends(get_db)):
    """Get all employees."""
    return db.query(Employee).order_by(Employee.employee_id).all()


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str, db: Session = Depends(get_db)):
    """Get a single employee by employee_id (business ID)."""
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")
    return employee


@router.delete("/{employee_id}", status_code=204)
def delete_employee(employee_id: str, db: Session = Depends(get_db)):
    """Delete an employee by employee_id. Attendance records are removed."""
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found.")
    db.delete(employee)
    db.commit()
    return None
