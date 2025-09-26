from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db=SQLAlchemy()
migrate=Migrate()
bcrypt=Bcrypt()
csrf=CSRFProtect()
login_manager=LoginManager()
login_manager.login_view="auth.login"

def create_app():
    app=Flask(__name__)
    
    app.config.from_object('config.Config')
    
    
    db.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app,db)
    login_manager.init_app(app)
    
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    
    @app.route("/")
    def home():
        return render_template("./user/index.html")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("./user/404.html")
    
    return app
    