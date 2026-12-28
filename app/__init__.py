from flask import Flask

from config import Config
from app.extensions import db, migrate, login_manager, csrf


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app import models
    from app.auth.routes import auth
    from app.dashboard.routes import dashboard
    from app.clients.routes import clients
    from app.cases.routes import cases
    from app.documents.routes import documents

    app.register_blueprint(auth)
    app.register_blueprint(dashboard)
    app.register_blueprint(clients)
    app.register_blueprint(cases)
    app.register_blueprint(documents)

    from app.tasks.routes import tasks
    from app.ai.routes import ai
    from app.cli import create_user

    app.register_blueprint(tasks)
    app.register_blueprint(ai)
    app.cli.add_command(create_user)

    return app
