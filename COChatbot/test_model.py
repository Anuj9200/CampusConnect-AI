from app import app
from models import User

with app.app_context():
    users = User.query.all()

    print("Total users:", len(users))

    for user in users:
        print(user.login_id, user.full_name, user.role)