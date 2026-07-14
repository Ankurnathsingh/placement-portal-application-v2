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


# ROLE BASED ACCESS DECORATOR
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
    

# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin/dashboard", methods=["GET"])
@role_required("admin")
def admin_dashboard():

    return jsonify({

        "total_students": Student.query.count(),

        "total_companies": Company.query.count(),

        "total_drives": PlacementDrive.query.count(),

        "total_applications": Application.query.count(),

        "active_page" : 'dashboard',

    }), 200

# ============================================================
# GET ALL STUDENTS
# ============================================================

@app.route("/admin/students", methods=["GET"])
@role_required("admin")
def get_students():

    students = Student.query.all()

    return jsonify({

        "students":[

            {

                "id": student.id,

                "full_name": student.full_name,

                "roll_no": student.roll_no,

                "department": student.department,

                "cgpa": student.cgpa,

                "email": student.email,

                "is_blacklisted": student.is_blacklisted

            }

            for student in students
        ]
    }),200


# ============================================================
# GET ONE STUDENT
# ============================================================

@app.route("/admin/students/<int:id>", methods=["GET"])
@role_required("admin")
def get_student(id):

    student = Student.query.get_or_404(id)


    return jsonify({

        "student":{

            "id": student.id,

            "full_name": student.full_name,

            "roll_no": student.roll_no,

            "department": student.department,

            "cgpa": student.cgpa,

            "email": student.email,

            "is_blacklisted": student.is_blacklisted,

            "resume_url":
                f"/static/resumes/{student.resume_link}"

        }

    }),200



# ============================================================
# BLACKLIST STUDENT
# ============================================================

@app.route(
    "/admin/students/<int:id>/blacklist",
    methods=["PATCH"]
)
@role_required("admin")
def blacklist_student(id):

    student = Student.query.get_or_404(id)

    student.is_blacklisted = True

    db.session.commit()


    return jsonify({

        "message":"Student blacklisted successfully."

    }),200


# ============================================================
# UNBLACKLIST STUDENT
# ============================================================

@app.route(
    "/admin/students/<int:id>/unblacklist",
    methods=["PATCH"]
)
@role_required("admin")
def unblacklist_student(id):

    student = Student.query.get_or_404(id)

    student.is_blacklisted = False

    db.session.commit()


    return jsonify({

        "message":"Student activated successfully."

    }),200


# ============================================================
# GET ALL COMPANIES
# ============================================================

@app.route("/admin/companies", methods=["GET"])
@role_required("admin")
def get_companies():

    companies = Company.query.all()

    return jsonify({

        "companies":[

            {

                "id": company.id,

                "full_name": company.full_name,

                "email": company.email,

                "website": company.website,

                "is_approved": company.is_approved,

                "is_blacklisted": company.is_blacklisted

            }

            for company in companies

        ]

    }),200

# ============================================================
# GET ONE COMPANY
# ============================================================

@app.route("/admin/companies/<int:id>", methods=["GET"])
@role_required("admin")
def get_company(id):

    company = Company.query.get_or_404(id)


    if company.is_blacklisted:

        status = "Blacklisted"

    elif company.is_approved:

        status = "Approved"

    else:

        status = "Pending"


    return jsonify({

        "company":{

            "id": company.id,

            "full_name": company.full_name,

            "email": company.email,

            "website": company.website,

            "address": company.address,

            "description": company.description,

            "status": status,

            "is_approved": company.is_approved,

            "is_blacklisted": company.is_blacklisted

        }

    }),200

# ============================================================
# APPROVE COMPANY
# ============================================================

@app.route(
    "/admin/companies/<int:id>/approve",
    methods=["PATCH"]
)
@role_required("admin")
def approve_company(id):

    company = Company.query.get_or_404(id)

    company.is_approved = True

    db.session.commit()

    return jsonify({

        "message":"Company approved successfully."

    }),200

# ============================================================
# REJECT COMPANY
# ============================================================

@app.route(
    "/admin/companies/<int:id>/reject",
    methods=["PATCH"]
)
@role_required("admin")
def reject_company(id):

    company = Company.query.get_or_404(id)

    company.is_approved = False

    db.session.commit()

    return jsonify({

        "message":"Company rejected successfully."

    }),200

# ============================================================
# BLACKLIST COMPANY
# ============================================================

@app.route(
    "/admin/companies/<int:id>/blacklist",
    methods=["PATCH"]
)
@role_required("admin")
def blacklist_company(id):

    company = Company.query.get_or_404(id)

    company.is_blacklisted = True


    for drive in company.drives:

        if drive.status != "closed":

            drive.status = "blocked"


    db.session.commit()


    return jsonify({

        "message":"Company blacklisted successfully."

    }),200

# ============================================================
# UNBLACKLIST COMPANY
# ============================================================

@app.route(
    "/admin/companies/<int:id>/unblacklist",
    methods=["PATCH"]
)
@role_required("admin")
def unblacklist_company(id):

    company = Company.query.get_or_404(id)

    company.is_blacklisted = False


    for drive in company.drives:

        if drive.status == "blocked":

            drive.status = "Pending"


    db.session.commit()


    return jsonify({

        "message":"Company activated successfully."

    }),200



# ============================================================
# GET ALL PLACEMENT DRIVES
# ============================================================

@app.route("/admin/drives", methods=["GET"])
@role_required("admin")
def get_drives():

    drives = PlacementDrive.query.all()

    return jsonify({

        "drives":[

            {

                "id": drive.id,

                "title": drive.title,

                "company_name": drive.company.full_name,

                "deadline": drive.deadline,

                "status": drive.status,

                "total_applications": len(drive.applications)

            }

            for drive in drives

        ]

    }),200


# ============================================================
# GET ONE DRIVE
# ============================================================

@app.route("/admin/drives/<int:id>", methods=["GET"])
@role_required("admin")
def get_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    return jsonify({

        "drive":{

            "id": drive.id,

            "title": drive.title,

            "description": drive.description,

            "salary": drive.salary,

            "location": drive.location,

            "deadline": drive.application_deadline,

            "status": drive.status,

            "company_name": drive.company.full_name,

            "total_applications": len(drive.applications)

        }

    }),200

# ============================================================
# APPROVE DRIVE
# ============================================================

@app.route(
    "/admin/drives/<int:id>/approve",
    methods=["PATCH"]
)
@role_required("admin")
def approve_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "approved"

    db.session.commit()

    return jsonify({

        "message":"Placement drive approved."

    }),200

# ============================================================
# REJECT DRIVE
# ============================================================

@app.route(
    "/admin/drives/<int:id>/reject",
    methods=["PATCH"]
)
@role_required("admin")
def reject_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "rejected"

    db.session.commit()

    return jsonify({

        "message":"Placement drive rejected."

    }),200

# ============================================================
# BLOCK DRIVE
# ============================================================

@app.route(
    "/admin/drives/<int:id>/block",
    methods=["PATCH"]
)
@role_required("admin")
def block_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "blocked"

    db.session.commit()

    return jsonify({

        "message":"Placement drive blocked."

    }),200


# ============================================================
# UNBLOCK DRIVE
# ============================================================

@app.route(
    "/admin/drives/<int:id>/unblock",
    methods=["PATCH"]
)
@role_required("admin")
def unblock_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "Pending"

    db.session.commit()

    return jsonify({

        "message":"Placement drive activated."

    }),200


# ============================================================
# GET ALL APPLICATIONS
# ============================================================

@app.route("/admin/applications", methods=["GET"])
@role_required("admin")
def get_applications():

    applications = Application.query.all()

    return jsonify({

        "applications":[

            {

                "id": application.id,

                "student_name": application.student.full_name,

                "roll_no": application.student.roll_no,

                "company_name": application.drive.company.full_name,

                "drive_title": application.drive.title,

                "status": application.status

            }

            for application in applications

        ]

    }),200

# ============================================================
# BLOCK APPLICATION
# ============================================================

@app.route(
    "/admin/applications/<int:id>/block",
    methods=["PATCH"]
)
@role_required("admin")
def block_application(id):

    application = Application.query.get_or_404(id)

    application.status = "blocked"

    db.session.commit()

    return jsonify({

        "message":"Application blocked."

    }),200

# ============================================================
# UNBLOCK APPLICATION
# ============================================================

@app.route(
    "/admin/applications/<int:id>/unblock",
    methods=["PATCH"]
)
@role_required("admin")
def unblock_application(id):

    application = Application.query.get_or_404(id)

    application.status = "applied"

    db.session.commit()

    return jsonify({

        "message":"Application activated."

    }),200

# ============================================================
# SEARCH
# ============================================================

@app.route("/admin/search", methods=["GET"])
@role_required("admin")
def admin_search():

    search_type = request.args.get("type")

    query = request.args.get("query")

    results = []


    if query:

        if search_type == "student":

            students = Student.query.filter(

                (Student.full_name.ilike(f"%{query}%")) |

                (Student.roll_no.ilike(f"%{query}%")) |

                (Student.email.ilike(f"%{query}%"))

            ).all()


            results = [

                {

                    "id": student.id,

                    "full_name": student.full_name,

                    "email": student.email

                }

                for student in students

            ]


        elif search_type == "company":

            companies = Company.query.filter(

                Company.full_name.ilike(f"%{query}%")

            ).all()

            results = [
                {

                    "id": company.id,

                    "full_name": company.full_name,

                    "email": company.email

                }
                for company in companies
            ]

    return jsonify({

        "results": results

    }),200

