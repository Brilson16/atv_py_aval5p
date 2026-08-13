from flask import Flask
from database import configure_database, init_db
from controllers.usuario_controller import usuario_bp
from controllers.chamado_controller import chamado_bp


def create_app():
    app = Flask(__name__)

    configure_database(app)

    with app.app_context():
        init_db()

    app.register_blueprint(usuario_bp)
    app.register_blueprint(chamado_bp)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
