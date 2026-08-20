import os

from flask import Flask, render_template

from config import config
from extensions import db, login_manager, csrf


def create_app(config_name=None):
    config_name = config_name or os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["IMAGE_UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["VIDEO_UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "error"

    from models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Blueprints
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.seeker import seeker_bp
    from routes.lister import lister_bp
    from routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(seeker_bp)
    app.register_blueprint(lister_bp)
    app.register_blueprint(admin_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    # Template helpers
    from utils.helpers import format_price
    from flask_wtf.csrf import generate_csrf

    @app.template_filter("price")
    def price_filter(value):
        return format_price(value)

    @app.context_processor
    def inject_globals():
        from models.property import PROPERTY_TYPES
        return {"PROPERTY_TYPES": PROPERTY_TYPES, "csrf_token": generate_csrf}

    with app.app_context():
        try:
            db.create_all()
        except Exception as exc:  # noqa: BLE001
            # Don't let a slow-starting database (common on first deploy,
            # while a managed Postgres instance is still coming up) crash
            # the whole app with an opaque traceback.
            app.logger.error("Could not create database tables on startup: %s", exc)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", True))
