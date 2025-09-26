from flask import Blueprint, render_template, url_for, redirect, flash, request
from app import db, bcrypt, login_manager
from app.models import model
from flask_login import login_user, logout_user, current_user, login_required

auth_bp = Blueprint("auth", __name__)

@login_manager.user_loader
def load_user(id):
    return model.User.query.get(int(id))

@auth_bp.route("/register", methods=["GET","POST"])
def Registeration():
    if current_user.is_authenticated:
        return redirect(url_for("user.all_books"))

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        
        # hash password
        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        # create user
        new_user = model.User(name=name, email=email, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("auth.login"))
    return render_template("auth/register.html")

@auth_bp.route("/login", methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("user.all_books"))

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        
        user = model.User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            flash("Logged in successfully!", "success")
            return redirect(url_for("user.all_books"))
        else:
            flash("Login failed. Check email and password.", "danger")
    return render_template("auth/login.html")

# # Dashboard (protected page)
# @auth_bp.route("/dashboard")
# @login_required
# def dashboard():
#     return f"Hello {current_user.name}, welcome to your dashboard!"


# Logout
@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
