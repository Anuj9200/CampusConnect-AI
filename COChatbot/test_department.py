from app import app
from models import Department

with app.app_context():
    departments = Department.query.all()

    for dept in departments:
        print(dept.department_id, dept.department_code, dept.department_name)