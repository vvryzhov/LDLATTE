"""
python -m scripts.create_admin
Требует DATABASE_URL_SYNC в окружении.
"""

import os
import sys

from sqlalchemy import select
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.core.security import hash_password
from app.database import SessionLocal
from app.models import User, UserRole


def main() -> None:
    email = os.environ.get("ADMIN_EMAIL", "admin@example.com")
    password = os.environ.get("ADMIN_PASSWORD", "change-me-now")
    session: Session = SessionLocal()
    try:
        r = session.execute(select(User).where(User.email == email))
        u = r.scalar_one_or_none()
        if u:
            print("User already exists:", email)
            return
        u = User(
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin.value,
        )
        session.add(u)
        session.commit()
        print("Admin created:", email)
    finally:
        session.close()


if __name__ == "__main__":
    main()
