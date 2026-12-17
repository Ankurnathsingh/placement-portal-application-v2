import os
import smtplib

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders


SMTP_SERVER_HOST = os.environ.get("SMTP_SERVER_HOST", "localhost")
SMTP_SERVER_PORT = int(os.environ.get("SMTP_SERVER_PORT", 1025))

SENDER_ADDRESS = "placementportal@donotreply.in"
SENDER_PASSWORD = ""


def send_email(
    to_address,
    subject,
    message,
    content="html",
    attachment_file=None,
):

    msg = MIMEMultipart()

    msg["From"] = SENDER_ADDRESS
    msg["To"] = to_address
    msg["Subject"] = subject

    if content == "html":

        msg.attach(
            MIMEText(message, "html")
        )

    else:

        msg.attach(
            MIMEText(message, "plain")
        )

    if attachment_file:

        with open(attachment_file, "rb") as attachment:

            part = MIMEBase(
                "application",
                "octet-stream",
            )

            part.set_payload(
                attachment.read()
            )

        encoders.encode_base64(part)

        part.add_header(
            "Content-Disposition",
            f"attachment; filename={attachment_file}",
        )

        msg.attach(part)

    server = smtplib.SMTP(
        host=SMTP_SERVER_HOST,
        port=SMTP_SERVER_PORT,
    )

    server.send_message(msg)

    server.quit()

    return True