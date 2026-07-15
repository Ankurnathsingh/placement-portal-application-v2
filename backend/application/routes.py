from functools import wraps
from datetime import datetime
import os
from app import cache

from flask import current_app as app, jsonify, request

from flask_jwt_extended import (
    verify_jwt_in_request,
    jwt_required,
    get_jwt_identity,
    create_access_token
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from werkzeug.utils import secure_filename

from .models import *

from flask import send_from_directory
from celery.result import AsyncResult

from .tasks import (
    student_csv_report,
    company_csv_report,
    monthly_placement_report,
)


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

def get_current_user_id():

    identity = get_jwt_identity()

    _, user_id = identity.split(":", 1)

    return int(user_id)


# ============================================================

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
            "message": f"Invalid registration role '{role}'"
        }), 400


    # STUDENT REGISTRATION

    if role == "student":

        full_name = request.form.get("full_name")
        roll_no = request.form.get("roll_no")
        department = request.form.get("department")
        cgpa = request.form.get("cgpa")
        education = request.form.get("education")
        skills = request.form.get("skills")
        experience = request.form.get("experience")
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
        
        try:
            cgpa = float(cgpa)
        except ValueError:
            return jsonify({
                "message": "Invalid CGPA"
            }), 400

        if cgpa < 0 or cgpa > 10:
            return jsonify({
                "message": "CGPA must be between 0 and 10"
            }), 400


        existing_email = Student.query.filter_by( email=email ).first()


        if existing_email:
            return jsonify({
                "message": "Email already exists"
            }), 409

        existing_roll = Student.query.filter_by( roll_no=roll_no ).first()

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
            cgpa=cgpa,
            education=education,
            skills=skills,
            experience=experience,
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

@app.route( "/admin/students/<int:id>/blacklist", methods=["PATCH"] )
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

@app.route( "/admin/students/<int:id>/unblacklist", methods=["PATCH"] )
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

@app.route( "/admin/companies/<int:id>/approve", methods=["PATCH"] )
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

@app.route("/admin/companies/<int:id>/reject", methods=["PATCH"] )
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

@app.route( "/admin/companies/<int:id>/blacklist", methods=["PATCH"] )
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

@app.route( "/admin/companies/<int:id>/unblacklist",  methods=["PATCH"] )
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
@cache.cached(timeout=300)

def get_drives():

    print("FETCHING FROM DATABASE")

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
        "drive": {
            "id": drive.id,
            "title": drive.title,
            "job_description": drive.job_description,
            "job_location": drive.job_location,
            "salary_package": drive.salary_package,
            "job_type": drive.job_type,
            "min_cgpa": drive.min_cgpa,
            "deadline": drive.deadline,
            "status": drive.status,
            "company_name": drive.company.full_name,
            "total_applications": len(drive.applications)
    }
}), 200

# ============================================================
# APPROVE DRIVE
# ============================================================

@app.route( "/admin/drives/<int:id>/approve", methods=["PATCH"] )
@role_required("admin")
def approve_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "approved"

    db.session.commit()

    cache.clear() 

    return jsonify({

        "message":"Placement drive approved."

    }),200

# ============================================================
# REJECT DRIVE
# ============================================================

@app.route( "/admin/drives/<int:id>/reject", methods=["PATCH"] )
@role_required("admin")
def reject_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "rejected"

    db.session.commit()

    cache.clear() 

    return jsonify({

        "message":"Placement drive rejected."

    }),200

# ============================================================
# BLOCK DRIVE
# ============================================================

@app.route( "/admin/drives/<int:id>/block",methods=["PATCH"])
@role_required("admin")
def block_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "blocked"

    db.session.commit()

    cache.clear() 

    return jsonify({

        "message":"Placement drive blocked."

    }),200


# ============================================================
# UNBLOCK DRIVE
# ============================================================

@app.route("/admin/drives/<int:id>/unblock", methods=["PATCH"])
@role_required("admin")
def unblock_drive(id):

    drive = PlacementDrive.query.get_or_404(id)

    drive.status = "Pending"

    db.session.commit()

    cache.clear() 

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

@app.route( "/admin/applications/<int:id>/block",methods=["PATCH"] )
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

@app.route("/admin/applications/<int:id>/unblock",methods=["PATCH"])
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



# ============================================================
# COMPANY DASHBOARD
# ============================================================

@app.route("/company/dashboard", methods=["GET"])
@role_required("company")
def company_dashboard():

    company_id = get_current_user_id()

    company = Company.query.get_or_404(company_id)


    total_drives = PlacementDrive.query.filter_by( company_id=company_id ).count()


    applications = ( Application.query.join(PlacementDrive) .filter( PlacementDrive.company_id == company_id ).all() )


    total_applications = len(applications)


    total_students = len(set(
        application.student_id
        for application in applications
    ))


    total_shortlisted = sum(
        1
        for application in applications
        if application.status == "shortlisted"
    )


    return jsonify({

        "company_name": company.full_name,

        "total_drives": total_drives,

        "total_applications": total_applications,

        "total_students": total_students,

        "total_shortlisted": total_shortlisted

    }), 200

# ============================================================
# GET COMPANY PROFILE
# ============================================================

@app.route("/company/profile", methods=["GET"])
@role_required("company")
def company_profile():

    company_id = get_current_user_id()

    company = Company.query.get_or_404(company_id)


    return jsonify({

        "company": {

            "id": company.id,
            "full_name": company.full_name,
            "email": company.email,
            "website": company.website,
            "address": company.address,
            "description": company.description,
            "is_approved": company.is_approved,
            "is_blacklisted": company.is_blacklisted
        }

    }), 200


# ============================================================
# UPDATE COMPANY PROFILE
# ============================================================

@app.route("/company/profile", methods=["PATCH"])
@role_required("company")
def update_company_profile():

    company_id = get_current_user_id()

    company = Company.query.get_or_404(company_id)

    data = request.get_json()


    email = data.get("email")
    password = data.get("password")
    website = data.get("website")
    address = data.get("address")
    description = data.get("description")


    if email and email != company.email:

        existing_company = Company.query.filter_by( email=email ).first()

        if existing_company:

            return jsonify({
                "message": "Email already exists"
            }), 409

        company.email = email

    if password:
        company.password = generate_password_hash(
            password
        )


    if website:
        company.website = website


    if address:
        company.address = address


    if description:
        company.description = description

    db.session.commit()

    return jsonify({
        "message": "Company profile updated successfully."
    }), 200


# ============================================================
# GET COMPANY PLACEMENT DRIVES
# ============================================================

@app.route("/company/drives", methods=["GET"])
@role_required("company")
def company_drives():

    company_id = get_current_user_id()


    drives = PlacementDrive.query.filter_by(
        company_id=company_id
    ).all()


    return jsonify({
        "drives": [
            {
                "id": drive.id,
                "title": drive.title,
                "deadline": drive.deadline,
                "status": drive.status,
                "total_applications": len( drive.applications)
            }
            for drive in drives
        ]
    }), 200

# ============================================================
# CREATE PLACEMENT DRIVE
# ============================================================

@app.route("/company/drives", methods=["POST"])
@role_required("company")
def create_company_drive():

    company_id = get_current_user_id()

    data = request.get_json()


    title = data.get("title")
    job_description = data.get("job_description")
    job_location = data.get("job_location")
    salary_package = data.get("salary_package")
    job_type = data.get("job_type")
    min_cgpa = data.get("min_cgpa")
    deadline = data.get("deadline")
    required_skills = data.get("required_skills")
    required_experience = data.get( "required_experience" )
    benefits = data.get("benefits")

    if (
        not title
        or not job_description
        or not job_location
        or not salary_package
        or not job_type
        or min_cgpa is None
        or not deadline
        or not required_skills
        or not required_experience
    ):

        return jsonify({
            "message": "All required drive fields are required"
        }), 400


    try:
        deadline_date = datetime.strptime( deadline, "%Y-%m-%d" ).date()
        min_cgpa = float(min_cgpa)

    except ValueError:
        return jsonify({
            "message": "Invalid deadline or minimum CGPA"
        }), 400


    new_drive = PlacementDrive(
        title=title,
        job_description=job_description,
        job_location=job_location,
        salary_package=salary_package,
        job_type=job_type,
        min_cgpa=min_cgpa,
        deadline=deadline_date,
        required_skills=required_skills,
        required_experience=required_experience,
        benefits=benefits,
        company_id=company_id
    )

    db.session.add(new_drive)
    db.session.commit()

    return jsonify({
        "message": "Placement drive created successfully.",
        "drive_id": new_drive.id
    }), 201


# ============================================================
# GET ONE COMPANY DRIVE
# ============================================================

@app.route( "/company/drives/<int:drive_id>", methods=["GET"])
@role_required("company")
def company_drive_detail(drive_id):

    company_id = get_current_user_id()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company_id
    ).first_or_404()

    return jsonify({
        "drive": {
            "id": drive.id,
            "title": drive.title,
            "job_description": drive.job_description,
            "job_location": drive.job_location,
            "salary_package": drive.salary_package,
            "job_type": drive.job_type,
            "min_cgpa": drive.min_cgpa,
            "deadline": drive.deadline,
            "required_skills": drive.required_skills,
            "required_experience": drive.required_experience,
            "benefits": drive.benefits,
            "status": drive.status,
            "total_applications": len(drive.applications)
        }
    }), 200


# ============================================================
# UPDATE PLACEMENT DRIVE
# ============================================================

@app.route( "/company/drives/<int:drive_id>", methods=["PATCH"])
@role_required("company")
def update_company_drive(drive_id):

    company_id = get_current_user_id()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company_id
    ).first_or_404()


    data = request.get_json()

    if data.get("title"):
        drive.title = data.get("title")

    if data.get("job_description"):
        drive.job_description = data.get(
            "job_description"
        )

    if data.get("job_location"):
        drive.job_location = data.get(
            "job_location"
        )

    if data.get("salary_package"):
        drive.salary_package = data.get(
            "salary_package"
        )

    if data.get("job_type"):
        drive.job_type = data.get("job_type")

    if data.get("min_cgpa") is not None:
        try:
            drive.min_cgpa = float(data.get("min_cgpa"))

        except ValueError:
            return jsonify({
                "message": "Invalid minimum CGPA"
            }), 400

    if data.get("deadline"):
        try:
            drive.deadline = datetime.strptime(data.get("deadline"), "%Y-%m-%d" ).date()

        except ValueError:
            return jsonify({
                "message": "Invalid deadline"
            }), 400

    if data.get("required_skills"):
        drive.required_skills = data.get(
            "required_skills"
        )

    if data.get("required_experience"):
        drive.required_experience = data.get(
            "required_experience"
        )

    if data.get("benefits") is not None:
        drive.benefits = data.get("benefits")

    db.session.commit()

    return jsonify({
        "message": "Placement drive updated successfully."
    }), 200


# ============================================================
# CLOSE PLACEMENT DRIVE
# ============================================================

@app.route("/company/drives/<int:drive_id>/close",methods=["PATCH"])
@role_required("company")
def close_company_drive(drive_id):

    company_id = get_current_user_id()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company_id
    ).first_or_404()

    if drive.status == "blocked":
        return jsonify({
            "message": "Blocked drive cannot be closed"
        }), 400

    drive.status = "closed"
    db.session.commit()

    return jsonify({
        "message": "Placement drive closed."
    }), 200


# ============================================================
# REOPEN PLACEMENT DRIVE
# ============================================================

@app.route("/company/drives/<int:drive_id>/open",methods=["PATCH"])
@role_required("company")
def open_company_drive(drive_id):

    company_id = get_current_user_id()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company_id
    ).first_or_404()

    if drive.status == "blocked":
        return jsonify({
            "message": "Blocked drive cannot be reopened"
        }), 400

    if drive.status != "closed":
        return jsonify({
            "message": "Only closed drives can be reopened"
        }), 400

    drive.status = "Pending"
    db.session.commit()

    return jsonify({
        "message":
            "Placement drive reopened and sent for admin approval."
    }), 200


# ============================================================
# GET COMPANY APPLICATIONS
# ============================================================

@app.route("/company/applications", methods=["GET"])
@role_required("company")
def company_applications():

    company_id = get_current_user_id()

    applications = ( Application.query.join(PlacementDrive)
        .filter( PlacementDrive.company_id == company_id)
        .all()
    )

    return jsonify({
        "applications": [
            {
                "id": application.id,
                "student_id": application.student.id,
                "student_name":application.student.full_name,
                "roll_no":application.student.roll_no,
                "drive_id": application.drive.id,
                "drive_title": application.drive.title,
                "deadline": application.drive.deadline,
                "applied_at": application.applied_at,
                "status": application.status,
                "feedback": application.feedback,
                "interview_date": application.interview_date,
                "interview_details":  application.interview_details
            }
            for application in applications
        ]
    }), 200


# ============================================================
# GET APPLICATIONS FOR ONE DRIVE
# ============================================================

@app.route( "/company/drives/<int:drive_id>/applications", methods=["GET"] )
@role_required("company")
def company_drive_applications(drive_id):

    company_id = get_current_user_id()

    drive = PlacementDrive.query.filter_by(
        id=drive_id,
        company_id=company_id
    ).first_or_404()

    return jsonify({
        "drive": {
            "id": drive.id,
            "title": drive.title
        },

        "applications": [
            {
                "id": application.id,
                "student_id":  application.student.id,
                "student_name":application.student.full_name,
                "roll_no":  application.student.roll_no,
                "department":  application.student.department,
                "cgpa":     application.student.cgpa,
                "status":   application.status,
                "applied_at":  application.applied_at,
                "feedback":    application.feedback,
                "interview_date": application.interview_date,
                "interview_details": application.interview_details
            }
            for application in drive.applications
        ]
    }), 200


# ============================================================
# UPDATE APPLICATION STATUS
# ============================================================

@app.route( "/company/applications/<int:application_id>/status", methods=["PATCH"])
@role_required("company")
def update_application_status(application_id):

    company_id = get_current_user_id()

    application = ( Application.query.join(PlacementDrive)
        .filter(
            Application.id == application_id,
            PlacementDrive.company_id == company_id
        ).first_or_404()
    )

    data = request.get_json()

    new_status = data.get("status")
    feedback = data.get("feedback")

    allowed_statuses = [
        "shortlisted",
        "selected",
        "rejected"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "message": "Invalid application status"
        }), 400

    if application.status == "blocked":
        return jsonify({
            "message": "Blocked application cannot be updated"
        }), 400

    application.status = new_status

    if feedback is not None:
        application.feedback = feedback

    db.session.commit()

    return jsonify({
        "message": "Application status updated successfully."
    }), 200


# ============================================================
# SCHEDULE INTERVIEW
# ============================================================

@app.route( "/company/applications/<int:application_id>/interview", methods=["POST"])
@role_required("company")
def schedule_interview(application_id):

    company_id = get_current_user_id()

    application = ( Application.query.join(PlacementDrive)
        .filter(
            Application.id == application_id,
            PlacementDrive.company_id == company_id
        ) .first_or_404()
    )

    if application.status != "shortlisted":
        return jsonify({
            "message":
                "Only shortlisted candidates can be scheduled for interview"
        }), 400

    data = request.get_json()

    interview_date = data.get("interview_date")
    interview_details = data.get( "interview_details")

    if not interview_date or not interview_details:
        return jsonify({
            "message":
                "Interview date and details are required"
        }), 400

    try:
        interview_datetime = datetime.strptime( interview_date, "%Y-%m-%dT%H:%M")

    except ValueError:
        return jsonify({
            "message": "Invalid interview date format"
        }), 400

    application.interview_date = interview_datetime
    application.interview_details = interview_details

    db.session.commit()

    return jsonify({
        "message": "Interview scheduled successfully."
    }), 200


# ============================================================
# GET APPLICANT STUDENT DETAILS
# ============================================================

@app.route( "/company/students/<int:student_id>", methods=["GET"])
@role_required("company")
def company_student_detail(student_id):

    company_id = get_current_user_id()

    application = ( Application.query.join(PlacementDrive)
        .filter(
            Application.student_id == student_id,
            PlacementDrive.company_id == company_id
        ).first()
    )

    if not application:
        return jsonify({
            "message":
                "Student has not applied to your company"
        }), 403

    student = Student.query.get_or_404(student_id)

    return jsonify({
        "student": {

            "id": student.id,
            "full_name": student.full_name,
            "roll_no": student.roll_no,
            "department": student.department,
            "cgpa": student.cgpa,
            "email": student.email,

            "resume_url":
                f"/static/resumes/{student.resume_link}",

            "is_blacklisted":student.is_blacklisted
        }
    }), 200


# ============================================================
# STUDENT DASHBOARD
# ============================================================

@app.route("/student/dashboard", methods=["GET"])
@role_required("student")
def student_dashboard():

    student_id = get_current_user_id()
    student = Student.query.get_or_404(student_id)


    total_drives = PlacementDrive.query.filter_by( status="approved" ).count()
    applications = Application.query.filter_by( student_id=student_id ).all()


    total_applications = len(applications)


    total_shortlisted = sum(
        1
        for application in applications
        if application.status == "shortlisted"
    )


    total_selected = sum(
        1
        for application in applications
        if application.status == "selected"
    )


    notifications = []


    for application in applications:

        if application.status == "shortlisted":
            if application.interview_date:
                message = (
                    f"{application.drive.title}: "
                    "Interview has been scheduled."
                )

            else:
                message = (
                    f"{application.drive.title}: "
                    "You have been shortlisted."
                )


        elif application.status == "rejected":
            message = (
                f"{application.drive.title}: "
                "Unfortunately, your application was not selected."
            )


        elif application.status == "selected":
            message = (
                f"{application.drive.title}: "
                "Congratulations! You have been selected."
            )


        elif application.status == "blocked":
            message = (
                f"{application.drive.title}: "
                "Your application has been blocked. Contact admin."
            )


        else:
            continue


        notifications.append({
            "application_id": application.id,
            "message": message,
            "status": application.status
        })


    return jsonify({
        "student_name": student.full_name,
        "total_drives": total_drives,
        "total_applications": total_applications,
        "total_shortlisted": total_shortlisted,
        "total_selected": total_selected,
        "notifications": notifications
    }), 200


# ============================================================
# GET STUDENT PROFILE
# ============================================================

@app.route("/student/profile", methods=["GET"])
@role_required("student")
def student_profile():

    student_id = get_current_user_id()
    student = Student.query.get_or_404(student_id)

    return jsonify({

        "student": {
            "id": student.id,
            "full_name": student.full_name,
            "roll_no": student.roll_no,
            "department": student.department,
            "cgpa": student.cgpa,
            "education": student.education,
            "skills": student.skills,
            "experience": student.experience,
            "email": student.email,

            "resume_url":
                f"/static/resumes/{student.resume_link}",

            "is_blacklisted": student.is_blacklisted
        }
    }), 200


# ============================================================
# UPDATE STUDENT PROFILE
# ============================================================

@app.route("/student/profile", methods=["PATCH"])
@role_required("student")
def update_student_profile():

    student_id = get_current_user_id()
    student = Student.query.get_or_404(student_id)


    email = request.form.get("email")
    password = request.form.get("password")
    roll_no = request.form.get("roll_no")
    department = request.form.get("department")
    cgpa = request.form.get("cgpa")
    education = request.form.get("education")
    skills = request.form.get("skills")
    experience = request.form.get("experience")
    resume = request.files.get("resume")


    # EMAIL

    if email and email != student.email:

        existing_student = Student.query.filter_by( email=email ).first()


        if existing_student:
            return jsonify({
                "message": "Email already exists"
            }), 409

        student.email = email


    # ROLL NUMBER
    if roll_no and roll_no != student.roll_no:
        existing_roll = Student.query.filter_by( roll_no=roll_no ).first()


        if existing_roll:
            return jsonify({
                "message": "Roll number already exists"
            }), 409

        student.roll_no = roll_no


    # PASSWORD
    if password:
        student.password = generate_password_hash( password )


    if department:
        student.department = department


    if cgpa:

        try:
            cgpa = float(cgpa)

        except ValueError:
            return jsonify({
                "message": "Invalid CGPA"
            }), 400


        if cgpa < 0 or cgpa > 10:
            return jsonify({
                "message": "CGPA must be between 0 and 10"
            }), 400

        student.cgpa = cgpa


    if education is not None:
        student.education = education


    if skills is not None:
        student.skills = skills


    if experience is not None:
        student.experience = experience


    # RESUME
    if resume:
        filename = secure_filename(resume.filename)

        upload_folder = os.path.join(app.root_path,"static","resumes")

        os.makedirs( upload_folder, exist_ok=True )

        filepath = os.path.join( upload_folder,filename)

        resume.save(filepath)

        student.resume_link = filename


    db.session.commit()


    return jsonify({
        "message":
            "Student profile updated successfully."
    }), 200


# ============================================================
# GET STUDENT PLACEMENT DRIVES
# ============================================================

@app.route("/student/drives", methods=["GET"])
@role_required("student")
def student_drives():

    student_id = get_current_user_id()
    student = Student.query.get_or_404(student_id)


    company = request.args.get("company")
    position = request.args.get("position")
    skills = request.args.get("skills")

    query = PlacementDrive.query.join(Company).filter(

        PlacementDrive.status.in_([ "approved", "closed"]),

        Company.is_approved == True,
        Company.is_blacklisted == False

    )


    if company:

        query = query.filter(
            Company.full_name.ilike(
                f"%{company}%"
            )
        )


    if position:

        query = query.filter(
            PlacementDrive.title.ilike(
                f"%{position}%"
            )
        )


    if skills:

        query = query.filter(
            PlacementDrive.required_skills.ilike(
                f"%{skills}%"
            )
        )


    drives = query.all()

    return jsonify({

        "student_cgpa": student.cgpa,
        "drives": [
            {
                "id": drive.id,
                "title": drive.title,
                "company_id": drive.company.id,
                "company_name":   drive.company.full_name,
                "job_location":   drive.job_location,
                "salary_package": drive.salary_package,
                "job_type":       drive.job_type,
                "min_cgpa":       drive.min_cgpa,
                "required_skills":drive.required_skills,
                "deadline":       drive.deadline,
                "status":         drive.status,

                "total_applications": len(drive.applications),

                "application": next(
                    (
                        {
                            "id": application.id,
                            "status": application.status
                        }

                        for application
                        in drive.applications
                        if application.student_id == student_id

                    ),

                    None
                )
            }
            for drive in drives
        ]
    }), 200


# ============================================================
# GET STUDENT DRIVE DETAILS
# ============================================================

@app.route("/student/drives/<int:drive_id>", methods=["GET"])
@role_required("student")
def student_drive_detail(drive_id):

    student_id = get_current_user_id()

    drive = PlacementDrive.query.get_or_404( drive_id )
    student = Student.query.get_or_404(student_id)

    if drive.status not in [ "approved", "closed" ]:

        return jsonify({
            "message":
                "Placement drive is not available"
        }), 403

    application = Application.query.filter_by(
        student_id=student_id,
        drive_id=drive_id
    ).first()


    return jsonify({
        "student_cgpa": student.cgpa,
        "drive": {
            "id": drive.id,
            "title": drive.title,
            "job_description":    drive.job_description,
            "job_location":       drive.job_location,
            "salary_package":     drive.salary_package,
            "job_type":           drive.job_type,
            "min_cgpa":           drive.min_cgpa,
            "deadline":           drive.deadline,
            "required_skills":    drive.required_skills,
            "required_experience":drive.required_experience,
            "benefits":           drive.benefits,
            "status":             drive.status,
            "company_id":         drive.company.id,
            "company_name":       drive.company.full_name,

            "application": (
                {
                    "id": application.id,
                    "status": application.status
                }
                if application else None
            )
        }
    }), 200

# ============================================================
# APPLY TO PLACEMENT DRIVE
# ============================================================

@app.route( "/student/drives/<int:drive_id>/apply", methods=["POST"] )
@role_required("student")
def student_apply_drive(drive_id):

    student_id = get_current_user_id()

    student = Student.query.get_or_404( student_id )

    drive = PlacementDrive.query.get_or_404( drive_id )

    if drive.status != "approved":
        return jsonify({
            "message":
                "Applications are not open for this drive"
        }), 400

    if drive.company.is_blacklisted:
        return jsonify({
            "message":
                "Company is currently unavailable"
        }), 400


    if drive.deadline < datetime.now().date():
        return jsonify({
            "message":
                "Application deadline has passed"
        }), 400


    if student.cgpa < drive.min_cgpa:
        return jsonify({
            "message":
                f"Minimum CGPA required is {drive.min_cgpa}"
        }), 400


    existing_application = Application.query.filter_by(
        student_id=student_id,
        drive_id=drive_id
    ).first()


    if existing_application:
        return jsonify({
            "message":
                "You have already applied to this drive"
        }), 409


    new_application = Application(  student_id=student_id,  drive_id=drive_id   )


    db.session.add(new_application)
    db.session.commit()

    return jsonify({
        "message":  "Application submitted successfully.",
        "application_id": new_application.id
    }), 201


# ============================================================
# WITHDRAW APPLICATION
# ============================================================

@app.route( "/student/applications/<int:application_id>/withdraw", methods=["DELETE"] )
@role_required("student")
def student_withdraw_application(application_id):

    student_id = get_current_user_id()

    application = Application.query.filter_by(
        id=application_id,
        student_id=student_id
    ).first_or_404()


    if application.status != "applied":
        return jsonify({
            "message":
                "Only active applications can be withdrawn"
        }), 400
    
    if application.drive.status == "closed":
        return jsonify({
            "message":
                "Applications cannot be withdrawn after the drive is closed"
        }), 400


    db.session.delete(application)
    db.session.commit()

    return jsonify({
        "message":
            "Application withdrawn successfully."
    }), 200


# ============================================================
# GET STUDENT APPLICATIONS  ------> used Caching
# ============================================================

@app.route("/student/applications", methods=["GET"])
@role_required("student")
def student_applications():
    
    student_id = get_current_user_id()

    applications = Application.query.filter_by( student_id=student_id ).order_by (
        Application.applied_at.desc()
    ).all()


    return jsonify({
        "applications": [
            {
                "id": application.id,
                "drive_id":          application.drive.id,
                "drive_title":       application.drive.title,
                "drive_status":      application.drive.status,
                "company_id":        application.drive.company.id,
                "company_name":      application.drive.company.full_name,
                "deadline":          application.drive.deadline,
                "applied_at":        application.applied_at,
                "status":            application.status,
                "feedback":          application.feedback,
                "interview_date":    application.interview_date,
                "interview_details": application.interview_details
            }
            for application in applications
        ]
    }), 200


# ============================================================
# GET STUDENT INTERVIEWS
# ============================================================

@app.route("/student/interviews", methods=["GET"])
@role_required("student")
def student_interviews():

    student_id = get_current_user_id()


    applications = Application.query.filter(
        Application.student_id == student_id,
        Application.interview_date.isnot(None)
    ).order_by(
        Application.interview_date.asc()
    ).all()


    return jsonify({
        "interviews": [
            {
                "application_id":      application.id,
                "drive_id":            application.drive.id,
                "drive_title":         application.drive.title,
                "company_name":        application.drive.company.full_name,
                "interview_date":      application.interview_date,
                "interview_details":   application.interview_details,
                "status":              application.status,
                "feedback":            application.feedback
            }
            for application in applications
        ]
    }), 200


# ============================================================
# GET COMPANY DETAILS FOR STUDENT
# ============================================================

@app.route( "/student/companies/<int:company_id>", methods=["GET"])
@role_required("student")
def student_company_detail(company_id):

    company = Company.query.get_or_404( company_id )


    if (
        not company.is_approved
        or company.is_blacklisted
    ):

        return jsonify({
            "message":
                "Company is currently unavailable"
        }), 403

    approved_drives = PlacementDrive.query.filter_by(
        company_id=company.id,
        status="approved"
    ).count()

    return jsonify({
        "company": {
            "id":          company.id,
            "full_name":   company.full_name,
            "email":       company.email,
            "website":     company.website,
            "address":     company.address,
            "description": company.description,
            "total_active_drives": approved_drives
        }
    }), 200




# =========================================================
# BACKEND JOBS - CSV EXPORT
# =========================================================


# ---------------------------------------------------------
# STUDENT CSV EXPORT
# ---------------------------------------------------------

@app.route(
    "/student/export-applications",
    methods=["POST"],
)
@jwt_required()
def export_student_applications():

    identity = get_jwt_identity()

    role, student_id = identity.split(":")

    if role != "student":

        return jsonify({
            "message": "Unauthorized access"
        }), 403

    student = Student.query.get(
        int(student_id)
    )

    if not student:

        return jsonify({
            "message": "Student not found"
        }), 404

    result = student_csv_report.delay(
        student.id
    )

    return jsonify({
        "message": "CSV export started",
        "task_id": result.id,
    }), 202


# ---------------------------------------------------------
# COMPANY CSV EXPORT
# ---------------------------------------------------------

@app.route(
    "/company/export-applications",
    methods=["POST"],
)
@jwt_required()
def export_company_applications():

    identity = get_jwt_identity()

    role, company_id = identity.split(":")

    if role != "company":

        return jsonify({
            "message": "Unauthorized access"
        }), 403

    company = Company.query.get(
        int(company_id)
    )

    if not company:

        return jsonify({
            "message": "Company not found"
        }), 404

    result = company_csv_report.delay(
        company.id
    )

    return jsonify({
        "message": "CSV export started",
        "task_id": result.id,
    }), 202


# ---------------------------------------------------------
# CHECK CSV TASK STATUS
# ---------------------------------------------------------

@app.route(
    "/csv-result/<task_id>",
    methods=["GET"],
)
def csv_result(task_id):

    result = AsyncResult(
        task_id,
        app=app.extensions["celery"],
    )

    print("TASK ID:", task_id)
    print("TASK STATUS:", result.status)
    print("TASK RESULT:", result.result)

    if result.status == "FAILURE":

        return jsonify({
            "status": "failed",
            "message": str(result.result),
        }), 200

    if result.status != "SUCCESS":

        return jsonify({
            "status": "pending",
        }), 200

    filename = result.result

    return jsonify({
        "status": "completed",
        "filename": filename,
    }), 200


# ---------------------------------------------------------
# DOWNLOAD GENERATED CSV
# ---------------------------------------------------------

@app.route(
    "/download-csv/<filename>",
    methods=["GET"],
)
def download_csv(filename):

    export_folder = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "static",
            "exports",
        )
    )

    print(
        "EXPORT FOLDER:",
        export_folder
    )

    print(
        "DOWNLOADING FILE:",
        filename
    )

    return send_from_directory(
        export_folder,
        filename,
        as_attachment=True,
    )



    # ---------------------------------------------------------
# TEST MONTHLY PLACEMENT REPORT
# ---------------------------------------------------------

@app.route(
    "/api/send-monthly-report",
    methods=["GET"],
)
def send_monthly_report():

    result = monthly_placement_report.delay()

    return jsonify({
        "message": "Monthly placement report job started",
        "task_id": result.id,
    }), 202