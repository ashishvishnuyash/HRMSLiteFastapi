# HRMS Lite – Backend (FastAPI)

Lightweight Human Resource Management System API. Provides employee management and daily attendance tracking.

## Tech stack

- **Framework:** FastAPI
- **ORM:** SQLAlchemy 2
- **Database:** SQLite (default); use `DATABASE_URL` for PostgreSQL
- **Validation:** Pydantic v2

## Run locally

1. **Create virtual environment and install dependencies**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate  # Linux/macOS
   pip install -r requirements.txt
   ```

2. **Start the server**

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **API docs**

   - Swagger UI: http://localhost:8000/docs  
   - ReDoc: http://localhost:8000/redoc  

## Environment (optional)

Create a `.env` file:

```env
DATABASE_URL=sqlite:///./hrms.db
# For PostgreSQL: DATABASE_URL=postgresql://user:pass@host/dbname
DEBUG=false
```

## API overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/employees` | Add employee (employee_id, full_name, email, department) |
| GET | `/api/employees` | List all employees |
| GET | `/api/employees/{employee_id}` | Get one employee (by business employee_id) |
| DELETE | `/api/employees/{employee_id}` | Delete employee |
| POST | `/api/attendance` | Mark attendance (employee_id, date, status: Present/Absent) |
| GET | `/api/attendance` | List attendance (optional: `employee_id`, `from_date`, `to_date`) |
| GET | `/api/attendance/employee/{employee_id}` | Attendance for one employee (optional date filters) |
| GET | `/api/dashboard` | Dashboard: counts and present days per employee |

**Note:** When marking attendance, `employee_id` in the body is the **internal numeric id** returned in the employee list (e.g. `GET /api/employees` → use each item’s `id`).

## Validation and errors

- **Required fields** and **email format** enforced by Pydantic.
- **Duplicate employee:** same `employee_id` or `email` → `400` with message.
- **Employee not found** (get/delete/attendance) → `404`.
- **Duplicate attendance** (same employee + date) → `400`.
- Invalid JSON or body → `422` with validation details.

## Assumptions / limitations

- Single admin; no authentication.
- Leave, payroll, and advanced HR features are out of scope.
- SQLite by default; for production, set `DATABASE_URL` to PostgreSQL (or another supported DB).
