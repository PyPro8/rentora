"""Shared Flask extension instances.

Kept in their own module (rather than inside models/__init__.py or app.py)
so both the models package and route blueprints can import them without
circular-import problems.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
