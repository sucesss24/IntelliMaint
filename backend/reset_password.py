
import getpass

from app.database import SessionLocal
from app.models import User
from app.auth.security import hash_password

email = "technician01@example.com"

new_password = getpass.getpass("Enter new Admin password: ")

if len(new_password) < 8:
    print("Password must contain at least 8 characters.")
    raise SystemExit(1)

db = SessionLocal()

try:
    user = db.query(User).filter(User.email == email).first()

    if not user:
        print("Admin account not found.")
    else:
        user.hashed_password = hash_password(new_password)
        db.commit()
        print("Admin password reset successfully.")

finally:
    db.close()
