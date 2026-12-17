from celery import shared_task

import csv
import datetime
import os
import requests

from jinja2 import Template

from .models import (
    Student,
    Company,
    PlacementDrive,
    Application,
)

from .mail import send_email


GCHAT_WEBHOOK_URL = os.environ.get("GCHAT_WEBHOOK_URL", "YOUR WEBHOOK URL")

# ---------------------------------------------------------
# TASK 1
# INTERVIEW REMINDER USING GOOGLE CHAT
# ---------------------------------------------------------

@shared_task(
    ignore_results=False,
    name="interview_reminder",
)
def interview_reminder():

    now = datetime.datetime.now()

    reminder_limit = now + datetime.timedelta(days=2)

    applications = Application.query.filter(
        Application.interview_date.isnot(None),
        Application.interview_date >= now,
        Application.interview_date <= reminder_limit,
    ).all()

    reminders_sent = 0

    for application in applications:

        student = application.student

        drive = application.drive

        company = drive.company

        interview_date = application.interview_date.strftime(
            "%d %B %Y at %I:%M %p"
        )

        text = f"""
            INTERVIEW REMINDER

            Student: {student.full_name}
            Company: {company.full_name}
            Position: {drive.title}
            Interview Date: {interview_date}

            Interview Details:
            {application.interview_details or "Please check the Placement Portal for interview details."}

            Please check the Placement Portal for more information.
            """

        if GCHAT_WEBHOOK_URL and GCHAT_WEBHOOK_URL != "YOUR WEBHOOK URL":

            try:

                response = requests.post(
                    GCHAT_WEBHOOK_URL,
                    json={
                        "text": text
                    },
                    timeout=10,
                )

                print(
                    "GChat response:",
                    response.status_code,
                )

                if response.ok:
                    reminders_sent += 1

            except requests.RequestException as error:

                print(
                    "GChat reminder failed:",
                    error,
                )

        else:

            print(
                "GCHAT_WEBHOOK_URL is not configured"
            )

    return (
        f"{reminders_sent} interview reminders sent"
    )


# ---------------------------------------------------------
# TASK 2
# MONTHLY PLACEMENT REPORT FOR COMPANIES
# ---------------------------------------------------------

@shared_task(
    ignore_results=False,
    name="monthly_placement_report",
)
def monthly_placement_report():

    companies = Company.query.filter_by(
        is_approved=True
    ).all()

    reports_sent = 0

    for company in companies:

        company_data = {
            "company_name": company.full_name,
            "email": company.email,
            "total_drives": 0,
            "total_applications": 0,
            "shortlisted_students": 0,
            "selected_students": 0,
            "rejected_students": 0,
            "drives": [],
        }

        drives = company.drives

        company_data["total_drives"] = len(drives)

        for drive in drives:

            applications = drive.applications

            total_applications = len(applications)

            shortlisted = sum(
                1
                for application in applications
                if application.status.lower()
                == "shortlisted"
            )

            selected = sum(
                1
                for application in applications
                if application.status.lower()
                == "selected"
            )

            rejected = sum(
                1
                for application in applications
                if application.status.lower()
                == "rejected"
            )

            company_data[
                "total_applications"
            ] += total_applications

            company_data[
                "shortlisted_students"
            ] += shortlisted

            company_data[
                "selected_students"
            ] += selected

            company_data[
                "rejected_students"
            ] += rejected

            company_data["drives"].append(
                {
                    "title": drive.title,
                    "applications": total_applications,
                    "shortlisted": shortlisted,
                    "selected": selected,
                    "rejected": rejected,
                }
            )

        mail_template = """
        <div style="font-family: Arial, sans-serif;">

            <h2>Monthly Placement Report</h2>

            <p>
                Dear {{ company.company_name }},
            </p>

            <p>
                Please find your monthly placement
                statistics below.
            </p>

            <h3>Overall Placement Statistics</h3>

            <table
                border="1"
                cellpadding="8"
                cellspacing="0"
            >

                <tr>
                    <th>Total Placement Drives</th>
                    <td>
                        {{ company.total_drives }}
                    </td>
                </tr>

                <tr>
                    <th>Total Applications</th>
                    <td>
                        {{ company.total_applications }}
                    </td>
                </tr>

                <tr>
                    <th>Shortlisted Students</th>
                    <td>
                        {{ company.shortlisted_students }}
                    </td>
                </tr>

                <tr>
                    <th>Selected Students</th>
                    <td>
                        {{ company.selected_students }}
                    </td>
                </tr>

                <tr>
                    <th>Rejected Students</th>
                    <td>
                        {{ company.rejected_students }}
                    </td>
                </tr>

            </table>


            <h3>Placement Drive Analytics</h3>

            <table
                border="1"
                cellpadding="8"
                cellspacing="0"
            >

                <tr>
                    <th>Placement Drive</th>
                    <th>Applications</th>
                    <th>Shortlisted</th>
                    <th>Selected</th>
                    <th>Rejected</th>
                </tr>

                {% for drive in company.drives %}

                <tr>

                    <td>
                        {{ drive.title }}
                    </td>

                    <td>
                        {{ drive.applications }}
                    </td>

                    <td>
                        {{ drive.shortlisted }}
                    </td>

                    <td>
                        {{ drive.selected }}
                    </td>

                    <td>
                        {{ drive.rejected }}
                    </td>

                </tr>

                {% endfor %}

            </table>

            <br>

            <p>
                Visit the Placement Portal for
                complete placement information.
            </p>

            <h4>
                Regards,
                <br>
                Placement Portal
                <br>
                IITM BS Degree
            </h4>

        </div>
        """

        message = Template(
            mail_template
        ).render(
            company=company_data
        )

        try:

            send_email(
                company.email,
                subject=(
                    "Monthly Placement Report "
                    "- Placement Portal"
                ),
                message=message,
            )

            reports_sent += 1

        except Exception as error:

            print(
                f"Report email failed for "
                f"{company.full_name}:",
                error,
            )

    return (
        f"{reports_sent} monthly placement "
        f"reports sent"
    )


# ---------------------------------------------------------
# TASK 3
# STUDENT APPLICATION HISTORY CSV EXPORT
# ---------------------------------------------------------

@shared_task(
    ignore_results=False,
    name="student_csv_report",
)
def student_csv_report(student_id):

    student = Student.query.get(student_id)

    if not student:

        return None

    export_folder = os.path.join(
        "static",
        "exports",
    )

    os.makedirs(
        export_folder,
        exist_ok=True,
    )

    csv_file_name = (
        f"student_applications_"
        f"{student.id}_"
        f"{datetime.datetime.now().strftime('%f')}"
        f".csv"
    )

    csv_file_path = os.path.join(
        export_folder,
        csv_file_name,
    )

    applications = Application.query.filter_by(
        student_id=student.id
    ).order_by(
        Application.applied_at.desc()
    ).all()

    with open(
        csv_file_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as csvfile:

        application_csv = csv.writer(csvfile)

        application_csv.writerow(
            [
                "Sr No.",
                "Company",
                "Position",
                "Applied Date",
                "Status",
                "Interview Date",
                "Interview Details",
                "Feedback",
            ]
        )

        sr_no = 1

        for application in applications:

            drive = application.drive

            company = drive.company

            applied_date = ""

            if application.applied_at:

                applied_date = (
                    application.applied_at.strftime(
                        "%d-%m-%Y %I:%M %p"
                    )
                )

            interview_date = ""

            if application.interview_date:

                interview_date = (
                    application.interview_date.strftime(
                        "%d-%m-%Y %I:%M %p"
                    )
                )

            application_csv.writerow(
                [
                    sr_no,
                    company.full_name,
                    drive.title,
                    applied_date,
                    application.status,
                    interview_date,
                    application.interview_details or "",
                    application.feedback or "",
                ]
            )

            sr_no += 1

    return csv_file_name


# ---------------------------------------------------------
# TASK 4
# COMPANY APPLICATION AND PLACEMENT HISTORY CSV EXPORT
# ---------------------------------------------------------

@shared_task(
    ignore_results=False,
    name="company_csv_report",
)
def company_csv_report(company_id):

    company = Company.query.get(company_id)

    if not company:

        return None

    export_folder = os.path.join(
        "static",
        "exports",
    )

    os.makedirs(
        export_folder,
        exist_ok=True,
    )

    csv_file_name = (
        f"company_applications_"
        f"{company.id}_"
        f"{datetime.datetime.now().strftime('%f')}"
        f".csv"
    )

    csv_file_path = os.path.join(
        export_folder,
        csv_file_name,
    )

    with open(
        csv_file_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as csvfile:

        application_csv = csv.writer(csvfile)

        application_csv.writerow(
            [
                "Sr No.",
                "Placement Drive",
                "Student",
                "Roll Number",
                "Student Email",
                "Applied Date",
                "Application Status",
                "Interview Date",
                "Interview Details",
                "Feedback",
            ]
        )

        sr_no = 1

        for drive in company.drives:

            applications = Application.query.filter_by(
                drive_id=drive.id
            ).order_by(
                Application.applied_at.desc()
            ).all()

            for application in applications:

                student = application.student

                applied_date = ""

                if application.applied_at:

                    applied_date = (
                        application.applied_at.strftime(
                            "%d-%m-%Y %I:%M %p"
                        )
                    )

                interview_date = ""

                if application.interview_date:

                    interview_date = (
                        application.interview_date.strftime(
                            "%d-%m-%Y %I:%M %p"
                        )
                    )

                application_csv.writerow(
                    [
                        sr_no,
                        drive.title,
                        student.full_name,
                        student.roll_no,
                        student.email,
                        applied_date,
                        application.status,
                        interview_date,
                        application.interview_details or "",
                        application.feedback or "",
                    ]
                )

                sr_no += 1

    return csv_file_name