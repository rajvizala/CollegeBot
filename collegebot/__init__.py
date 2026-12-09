"""CollegeBot web application."""

from flask import Flask


def create_app():
    """Create the CollegeBot application."""
    app = Flask(__name__, static_folder=None)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app
