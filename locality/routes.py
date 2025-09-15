import os

from flask import Blueprint, render_template, redirect, url_for, request, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import User, db, AdministrativeDivision, Country, Locality

locality_bp = Blueprint("locality", __name__)

@locality_bp.route("/list/<int:id>")
def list(id):
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])

    admindiv = AdministrativeDivision.query.get_or_404(id)
    country = Country.query.get_or_404(admindiv.country_id)
    localities = Locality.query.filter_by(administrativedivision_id=admindiv.id).all()

    return render_template("locality_list.html", localities=localities, admindiv=admindiv, country=country, user=user)

@locality_bp.route("/create/<int:admindiv_id>", methods=["GET", "POST"])
def create(admindiv_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    admindiv = AdministrativeDivision.query.get_or_404(admindiv_id)
    country = Country.query.get_or_404(admindiv.country_id)

    if request.method == "POST":
        locality_class = request.form.get("locality_class")
        official_name = request.form.get("official_name")
        about = request.form.get("about")
        population = request.form.get("population")

        locality = Locality(official_name=official_name, about=about, administrativedivision_id=admindiv.id, locality_class=locality_class, population=population)

        db.session.add(locality)
        db.session.commit()

        return redirect(url_for("locality.view", id=locality.id))

    return render_template("locality_editor.html", locality=None)

@locality_bp.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    locality = Locality.query.get_or_404(id)
    admindiv = AdministrativeDivision.query.get_or_404(locality.administrativedivision_id)
    country = Country.query.get_or_404(admindiv.country_id)

    if country.user_id != user.id:
        return redirect(url_for("locality.view", id=id))

    if request.method == "POST":
        locality.official_name = request.form.get("official_name")
        locality.about = request.form.get("about")
        locality.locality_class = request.form.get("locality_class")
        locality.population = request.form.get("population")

        db.session.commit()

        return redirect(url_for("locality.view", id=locality.id))

    return render_template("locality_editor.html", user=user, locality=locality)

@locality_bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    locality = Locality.query.get_or_404(id)
    admindiv = AdministrativeDivision.query.get_or_404(locality.administrativedivision_id)
    country = Country.query.get_or_404(admindiv.country_id)

    if country.user_id != user.id:
        return redirect(url_for("locality.view", id=id))

    db.session.delete(locality)
    db.session.commit()

    return redirect(url_for("locality.list", id=admindiv.id))

@locality_bp.route("/view/<int:id>")
def view(id):
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])

    locality = Locality.query.get_or_404(id)
    admindiv = AdministrativeDivision.query.get_or_404(locality.administrativedivision_id)
    country = Country.query.get_or_404(admindiv.country_id)

    return render_template("locality_view.html", locality=locality, admindiv=admindiv, country=country, user=user)
