
import sys

from app.database import SessionLocal
from app.models import User

if len(sys.argv) != 3:
    print("Usage: python promote_admin.py email role")
    raise SystemExit(1)

email = sys.argv[1]
role = sys.argv[2]

allowed_roles = ["Admin", "Maintenance Manager", "Technician"]

if role not in allowed_roles:
    print("Invalid role.")
    raise SystemExit(1)

db = SessionLocal()

try:
    user = db.query(User).filter(User.email == email).first()

    if not user:
        print("User not found.")
    else:
        user.role = role
        db.commit()
        print(f"{user.username} is now {role}.")

finally:
    db.close()
