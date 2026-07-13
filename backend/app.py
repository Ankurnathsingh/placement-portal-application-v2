#Starting of the app
from flask import Flask
from application.models import db
from application.config import LocalDevelopmentConfig
from application.security import jwt
from flask_cors import CORS


app = None

def create_app():
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig) # making db
    db.init_app(app)  #Flask app connected to db
    jwt.init_app(app)
    CORS(app)
    app.app_context().push() #Direct access to other modules
    app.debug=True
    print("App has started...")
    return app

#setup 
app = create_app()

from application.routes import *

if __name__ == "__main__":
    app.run()