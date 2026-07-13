from app import app
from application.models import db, Admin
from werkzeug.security import generate_password_hash

with app.app_context():
    db.create_all()

    admin = Admin.query.first()

    if admin:
        # Update existing admin
        admin.full_name = "Placement Admin"
        admin.email = "admin@college.com"
        admin.password = generate_password_hash("admin123")
        print("Admin updated successfully!")
    else:
        # Create new admin
        admin = Admin(
            full_name="Placement Admin",
            email="admin@college.com",
            password=generate_password_hash("admin123")
        )
        db.session.add(admin)
        print("Admin created successfully!")

    db.session.commit()