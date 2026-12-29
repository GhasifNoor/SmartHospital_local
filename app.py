"""
Smart Hospital Appointment System - application entry point.
Run:  python app.py   then open http://127.0.0.1:5000
"""
import os

from flask import Flask, render_template

import db
from config import Config
from routes.auth import auth_bp
from routes.user import user_bp
from routes.admin import admin_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp, url_prefix="/patient")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.context_processor
    def template_helpers():
        # Sidebar only shows links to pages that exist -> no dead links
        def has_page(endpoint):
            return endpoint in app.view_functions
        return {"has_page": has_page}

    @app.template_filter("date")
    def format_date(value, fmt="%d %b %Y"):
        return value.strftime(fmt) if value else "-"

    @app.template_filter("money")
    def format_money(value):
        return f"Rs. {value:,.0f}" if value is not None else "-"

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=os.environ.get("FLASK_DEBUG") == "1")
