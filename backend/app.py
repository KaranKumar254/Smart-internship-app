import os
from flask import Flask
from dotenv import load_dotenv

from .config import Config
from .db import init_db


def create_app():
    # Load .env if present
    load_dotenv()

    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), "..", "templates"),
        static_folder=os.path.join(os.path.dirname(__file__), "..", "static"),
    )

    app.config.from_object(Config)

    # Upload size limit
    app.config["MAX_CONTENT_LENGTH"] = Config.MAX_CONTENT_LENGTH

    init_db(app)

    from .routes_auth import bp as auth_bp
    from .routes_main import bp as main_bp
    from .routes_admin import bp as admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)

    # Jinja globals
    from .utils import current_user

    @app.context_processor
    def inject_user():
        return {"current_user": current_user(app)}

    # Auto-seed sample internships if DB empty
    try:
        if app.mongo["internships"].count_documents({}) == 0:
            from .seed import main as seed_main

            seed_main()
    except Exception:
        # If Mongo isn't running, don't crash at import
        pass

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000)
