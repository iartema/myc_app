from flask import Flask
from models import db
from auth.routes import auth_bp
from main.routes import main_bp
from country.routes import country_bp
from admindiv.routes import admindiv_bp
from locality.routes import locality_bp

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "supersecret"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["UPLOAD_FOLDER"] = "static/uploads"

    db.init_app(app)

    # register blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(country_bp, url_prefix="/country")
    app.register_blueprint(admindiv_bp, url_prefix="/admindiv")
    app.register_blueprint(locality_bp, url_prefix="/locality")
    app.register_blueprint(main_bp, url_prefix="/")

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)