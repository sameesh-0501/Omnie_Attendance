"""Employee database queries."""

from sqlalchemy.orm import Session

from domain.employee.model import Employee


def get_by_email(db: Session, email: str):
    return db.query(Employee).filter(Employee.email == email).first()


def get_by_employee_code(db: Session, employee_code: str):
    return (
        db.query(Employee)
        .filter(Employee.employee_code == employee_code)
        .first()
    )


def get_by_id(db: Session, user_id: int):
    return db.query(Employee).filter(Employee.id == user_id).first()


def create_employee(
    db: Session,
    employee_data: dict,
    *,
    commit: bool = True,
):
    employee = Employee(**employee_data)
    db.add(employee)
    db.flush()

    if commit:
        db.commit()
        db.refresh(employee)

    return employee


def update_employee(db: Session, employee_code: str, update_data: dict):
    employee = get_by_employee_code(db, employee_code)
    if not employee:
        return None

    for key, value in update_data.items():
        setattr(employee, key, value)

    db.commit()
    db.refresh(employee)
    return employee


def delete_employee(db: Session, employee_code: str):
    employee = get_by_employee_code(db, employee_code)
    if not employee:
        return None

    employee.status = "inactive"
    db.commit()
    db.refresh(employee)
    return employee


def list_all(db: Session):
    return db.query(Employee).all()


def has_employees_in_department(db: Session, department_id: int):
    return (
        db.query(Employee).filter(Employee.department_id == department_id).first()
        is not None
    )


def has_manager_references(db: Session, manager_id: int):
    return (
        db.query(Employee).filter(Employee.manager_id == manager_id).first()
        is not None
    )
