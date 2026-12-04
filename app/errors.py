"""Custom error pages. They never show stack traces or internal details."""

from flask import render_template


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(error):
        return render_template("errors/400.html"), 400

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        app.logger.error("Internal server error: %s", error)
        return render_template("errors/500.html"), 500
