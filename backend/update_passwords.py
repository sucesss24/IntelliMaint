
from getpass import getpass

from app.database import SessionLocal
from app.models import User
from app.auth.security import hash_password


def update_user_password(db, email, password):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        print(f"Account not found: {email}")
        return

    user.hashed_password = hash_password(password)
    db.commit()

    print(f"Password updated successfully for {email}")


def main():
    db = SessionLocal()

    try:
        accounts = [
            ("admin01@example.com", "Admin"),
            ("manager01@example.com", "Manager"),
            ("tech01@example.com", "Technician"),
        ]

        for email, role in accounts:
            print(f"\nEnter new password for {role} ({email})")
            password = getpass("New password: ")
            confirm = getpass("Confirm password: ")

            if password != confirm:
                print("Passwords do not match. Skipping this account.")
                continue

            if len(password) < 8:
                print("Password must contain at least 8 characters.")
                continue

            update_user_password(db, email, password)

    finally:
        db.close()


if __name__ == "__main__":
    main()
