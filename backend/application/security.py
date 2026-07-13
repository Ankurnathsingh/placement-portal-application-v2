from flask_jwt_extended import JWTManager
from application.models import Admin, Student, Company


jwt = JWTManager()


@jwt.user_identity_loader
def user_identity_lookup(user):

    if isinstance(user, Admin):
        return f"admin:{user.id}"

    elif isinstance(user, Student):
        return f"student:{user.id}"

    elif isinstance(user, Company):
        return f"company:{user.id}"

    raise ValueError("Invalid user type")


@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):

    identity = jwt_data["sub"]

    role, user_id = identity.split(":")

    user_id = int(user_id)

    if role == "admin":
        return Admin.query.get(user_id)

    elif role == "student":
        return Student.query.get(user_id)

    elif role == "company":
        return Company.query.get(user_id)

    return None