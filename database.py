from pathlib import Path
from flask_sqlalchemy import SQLAlchemy

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "helpdesk.db"

db = SQLAlchemy()


def configure_database(app):
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DATABASE_PATH}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)


def init_db():
    from models.usuario import Usuario
    from models.chamado import Chamado

    db.create_all()
