from functools import wraps
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt_identity,
    create_access_token, 
    current_user, 
    jwt_required 
)
from flask import current_app as app, jsonify, request, abort
from .models import *



def role_required(required_role):

    def decorator(fn):

        @wraps(fn)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            identity = get_jwt_identity()

            role, user_id = identity.split(":")

            if role != required_role:
                return jsonify({
                    "message": "Access denied"
                }), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator