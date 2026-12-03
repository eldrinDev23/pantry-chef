from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
csrf = CSRFProtect()

def create_app(config=Config):
    app = Flask(__name__)
    app.config.from_object(config)
    db.init_app(app); login_manager.init_app(app); csrf.init_app(app)
    from .routes import auth, recipes, favourites, history
    for m in (auth, recipes, favourites, history):
        app.register_blueprint(m.bp)
    @app.errorhandler(404)
    def nf(e): return render_template("error.html", msg="Page not found"), 404
    @app.errorhandler(500)
    def ise(e): return render_template("error.html", msg="Something went wrong on our side"), 500
    with app.app_context():
        db.create_all()
    return app
