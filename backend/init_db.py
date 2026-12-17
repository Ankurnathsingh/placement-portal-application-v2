from werkzeug.security import generate_password_hash

from app import app
from application.models import Admin, db


def init_db():
    """Ensure database tables exist and seed the default admin on first run."""
    with app.app_context():
        db.create_all()

        if not Admin.query.first():
            admin = Admin(
                full_name="Placement Admin",
                email="admin@college.com",
                password=generate_password_hash("admin123"),
            )
            db.session.add(admin)
            db.session.commit()
            print("Default admin created (admin@college.com).")
        else:
            print("Database already initialized.")


if __name__ == "__main__":
    init_db()
