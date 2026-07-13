from functools import wraps
import os

from flask import current_app as app, jsonify, request

from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt_identity,
    create_access_token
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from werkzeug.utils import secure_filename

from .models import *


# ============================================================
# ROLE BASED ACCESS DECORATOR
# ============================================================

def role_required(required_role):

    def decorator(fn):

        @wraps(fn)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            identity = get_jwt_identity()

            role, _ = identity.split(":", 1)

            if role != required_role:
                return jsonify({
                    "message": "Access denied"
                }), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator



@app.route("/signin", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")
    role = data.get("role")

    if not email or not password or not role:
        return jsonify({
            "message": "Email, password and role are required"
        }), 400


    model_map = {
        "admin": Admin,
        "student": Student,
        "company": Company
    }


    if role not in model_map:
        return jsonify({
            "message": "Invalid role"
        }), 400


    Model = model_map[role]

    user = Model.query.filter_by(
        email=email
    ).first()


    if not user:
        return jsonify({
            "message": "Incorrect email"
        }), 401


    if not check_password_hash(user.password, password):
        return jsonify({
            "message": "Incorrect password"
        }), 401


    if role == "student" and user.is_blacklisted:

        return jsonify({
            "message": "Your account has been blacklisted"
        }), 403


    if role == "company":

        if user.is_blacklisted:

            return jsonify({
                "message": "Your company has been blacklisted"
            }), 403


        if not user.is_approved:

            return jsonify({
                "message": "Company registration is awaiting admin approval"
            }), 403


    access_token = create_access_token(
        identity=user
    )


    return jsonify({
        "message": "Signin successful",
        "access_token": access_token,
        "role": role
    }), 200


@app.route("/signup", methods=["POST"])
def signup():

    role = request.form.get("role")


    if role not in ["student", "company"]:

        return jsonify({
            "message": "Invalid registration role"
        }), 400


    # STUDENT REGISTRATION

    if role == "student":

        full_name = request.form.get("full_name")
        roll_no = request.form.get("roll_no")
        department = request.form.get("department")
        cgpa = request.form.get("cgpa")
        email = request.form.get("email")
        password = request.form.get("password")

        resume = request.files.get("resume")


        if (
            not full_name
            or not roll_no
            or not department
            or not cgpa
            or not email
            or not password
            or not resume
        ):

            return jsonify({
                "message": "All student fields are required"
            }), 400


        existing_email = Student.query.filter_by(
            email=email
        ).first()


        if existing_email:

            return jsonify({
                "message": "Email already exists"
            }), 409


        existing_roll = Student.query.filter_by(
            roll_no=roll_no
        ).first()


        if existing_roll:

            return jsonify({
                "message": "Roll number already exists"
            }), 409


        filename = secure_filename(resume.filename)

        upload_folder = os.path.join(
            app.root_path,
            "static",
            "resumes"
        )

        os.makedirs(
            upload_folder,
            exist_ok=True
        )

        filepath = os.path.join(
            upload_folder,
            filename
        )

        resume.save(filepath)


        new_student = Student(
            full_name=full_name,
            roll_no=roll_no,
            department=department,
            cgpa=float(cgpa),
            resume_link=filename,
            email=email,
            password=generate_password_hash(password)
        )


        db.session.add(new_student)

        db.session.commit()


        return jsonify({
            "message": "Student registered successfully"
        }), 201


    # COMPANY REGISTRATION

    if role == "company":

        full_name = request.form.get("full_name")
        website = request.form.get("website")
        address = request.form.get("address")
        description = request.form.get("description")
        email = request.form.get("email")
        password = request.form.get("password")


        if (
            not full_name
            or not website
            or not address
            or not description
            or not email
            or not password
        ):

            return jsonify({
                "message": "All company fields are required"
            }), 400


        existing_company = Company.query.filter_by(
            email=email
        ).first()


        if existing_company:

            return jsonify({
                "message": "Company already exists"
            }), 409


        new_company = Company(
            full_name=full_name,
            website=website,
            address=address,
            description=description,
            email=email,
            password=generate_password_hash(password)
        )


        db.session.add(new_company)

        db.session.commit()


        return jsonify({
            "message": "Company registered successfully. Awaiting admin approval."
        }), 201