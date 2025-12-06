from flask import Flask
from .routes import main as main_blueprint
import os

def create_app():
    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates"
    )

    # ------------------------------------
    # SECRET KEY (Persistent & Secure)
    # ------------------------------------
    # Do NOT regenerate secret key on every restart.
    # Store it permanently in a file.
    secret_key_path = os.path.join(os.path.dirname(__file__), "secret.key")

    # If key does not exist, generate and save it
    if not os.path.exists(secret_key_path):
        with open(secret_key_path, "wb") as f:
            f.write(os.urandom(24))

    # Load the secret key
    with open(secret_key_path, "rb") as f:
        app.secret_key = f.read()

    # ------------------------------------
    # Flask Configs
    # ------------------------------------
    app.config["SESSION_PERMANENT"] = True
    app.config["SESSION_COOKIE_NAME"] = "book_library_session"

    # ------------------------------------
    # Register routes
    # ------------------------------------
    app.register_blueprint(main_blueprint)

    return app
