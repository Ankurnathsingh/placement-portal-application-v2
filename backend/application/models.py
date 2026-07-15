from flask_sqlalchemy import SQLAlchemy

db=SQLAlchemy()

class Admin(db.Model):
    __tablename__ = "admin"
    
    id = db.Column(db.Integer,primary_key=True)
    full_name = db.Column(db.String,nullable=False)
    email = db.Column(db.String,unique=True,nullable=False)
    password = db.Column(db.String,nullable=False)

class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String, nullable=False)
    roll_no = db.Column(db.String, unique=True, nullable=False)
    department = db.Column(db.String,nullable=False)
    cgpa = db.Column(db.Float,nullable=False)
    resume_link = db.Column(db.String,nullable=False)
    is_blacklisted = db.Column(db.Boolean, default=False)
    education = db.Column(db.Text, nullable=True)
    skills = db.Column(db.Text, nullable=True)
    experience = db.Column(db.Text, nullable=True)

    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)

    applications = db.relationship("Application", backref="student", cascade="all, delete") #One Student → Many Applications

class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String, nullable=False)
    website = db.Column(db.String, nullable=False)
    address = db.Column(db.String, nullable=False)
    description = db.Column(db.Text, nullable=False)

    is_approved = db.Column(db.Boolean, nullable=True)
    is_blacklisted = db.Column(db.Boolean, default=False)

    email = db.Column(db.String, unique=True, nullable=False)
    password = db.Column(db.String, nullable=False)

    drives = db.relationship("PlacementDrive", backref="company", cascade="all, delete")

class PlacementDrive(db.Model):
    __tablename__ = "placement_drives"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    job_location = db.Column(db.String, nullable=False)
    salary_package = db.Column(db.String, nullable=False)
    job_type = db.Column(db.String, nullable=False)
    min_cgpa = db.Column(db.Float, nullable=False)
    deadline = db.Column(db.Date, nullable=False)

    required_skills = db.Column(db.Text, nullable=False)
    required_experience = db.Column(db.String, nullable=False)
    benefits = db.Column(db.Text, nullable=True)

    status = db.Column(db.String, default="Pending") # Pending , approved , rejected , blocked , closed

    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)

    applications = db.relationship("Application", backref="drive", cascade="all, delete")


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("placement_drives.id"), nullable=False)

    status = db.Column(db.String, default="applied") # applied, shortlisted, rejected, selected, blocked

    feedback = db.Column(db.Text, nullable=True)
    interview_date = db.Column(db.DateTime, nullable=True)
    interview_details = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, default=db.func.current_timestamp())