import os

from flask import Blueprint, render_template, redirect, url_for, request, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import User, db, Country, Locality

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        username = request.form.get("username")
        password = generate_password_hash(request.form.get("password"))

        avatar = request.files["avatar"]
        filename = secure_filename(avatar.filename)
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)
        avatar.save(os.path.join(upload_folder, filename))

        user = User(name=name, username=username, password=password, avatar=filename)
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id

        return redirect(url_for("main.home"))

    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            return redirect(url_for("main.home"))
        else:
            return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")

@auth_bp.route("/logout")
def logout():
    session.pop("user_id")
    return redirect(url_for("main.home"))

@auth_bp.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    countries = Country.query.filter_by(user_id=user.id)

    return render_template("profile.html", user=user, countries=countries)

@auth_bp.route("/profile/<username>")
def profile_username(username):
    user = User.query.filter_by(username=username).first()
    if not user:
        return redirect(url_for("main.home"))

    return render_template("profile.html", user=user)

@auth_bp.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        user.name = request.form.get("name")

        new_password = request.form.get("password")
        if new_password:
            user.password = generate_password_hash(new_password)

        avatar = request.files.get("avatar")
        if avatar and avatar.filename:
            filename = secure_filename(avatar.filename)
            upload_folder = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_folder, exist_ok=True)
            avatar.save(os.path.join(upload_folder, filename))
            user.avatar = filename

        db.session.commit()
        return redirect(url_for("auth.profile"))

    return render_template("profile_edit.html", user=user)
