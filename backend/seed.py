"""Seed the database with demo users for development/testing."""

from app.database import engine, SessionLocal, Base
from app.models.user import User
from app.services.auth_service import hash_password

DEMO_USERS = [
    {
        "email": "teacher@demo.com",
        "username": "teacher_demo",
        "password": "demo1234",
        "role": "teacher",
    },
    {
        "email": "student@demo.com",
        "username": "student_demo",
        "password": "demo1234",
        "role": "student",
    },
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for u in DEMO_USERS:
            existing = db.query(User).filter(User.email == u["email"]).first()
            if existing:
                print(f"  Skipped {u['email']} (already exists)")
                continue
            user = User(
                email=u["email"],
                username=u["username"],
                hashed_password=hash_password(u["password"]),
                role=u["role"],
            )
            db.add(user)
            db.commit()
            print(f"  Created {u['role']}: {u['email']}")
        print("\nDemo accounts ready:")
        print("  Teacher: teacher@demo.com / demo1234")
        print("  Student: student@demo.com / demo1234")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
