import os

from flask import Flask
from flask_cors import CORS
from celery.schedules import crontab

from application.models import db
from application.config import LocalDevelopmentConfig
from application.security import jwt
from application.celery_init import celery_init_app
from flask_caching import Cache


app = None
cache = Cache()

def create_app():

    app = Flask(__name__)

    app.config.from_object(
        LocalDevelopmentConfig
    )
    
    app.config["CACHE_TYPE"] = "RedisCache"
    app.config["CACHE_REDIS_HOST"] = os.environ.get("REDIS_HOST", "localhost")
    app.config["CACHE_REDIS_PORT"] = int(os.environ.get("REDIS_PORT", 6379))
    app.config["CACHE_REDIS_DB"] = int(os.environ.get("CACHE_REDIS_DB", 1))
    app.config["CACHE_DEFAULT_TIMEOUT"] = 300


    db.init_app(app)

    jwt.init_app(app)

    CORS(app)

    app.app_context().push()

    app.debug = True

    print("App has started...")

    return app


app = create_app()
cache.init_app(app)

celery = celery_init_app(app)


from application.tasks import (
    interview_reminder,
    monthly_placement_report,
)


celery.autodiscover_tasks(
    ["application"]
)


@celery.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):

    sender.add_periodic_task(
        crontab(minute="*/2"),
        interview_reminder.s(),
    )

    sender.add_periodic_task(
        crontab(minute="*/2"),
        monthly_placement_report.s(),
    )


from application.routes import *


if __name__ == "__main__":

    app.run(
        host=os.environ.get("FLASK_HOST", "127.0.0.1"),
        port=int(os.environ.get("FLASK_PORT", 5000)),
    )