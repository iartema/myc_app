import os

from flask import Blueprint, render_template, redirect, url_for, request, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import User, db, Country, Locality, AdministrativeDivision

country_bp = Blueprint("country", __name__)

@country_bp.route("/create", methods=["GET", "POST"])
def create():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        official_name = request.form.get("official_name")
        international_name = request.form.get("international_name")
        about = request.form.get("about")

        flag = request.files["flag"]
        if not flag:
            return render_template("country_editor.html", user=user, country=None)
        filename = secure_filename(flag.filename)
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)
        flag.save(os.path.join(upload_folder, filename))

        country = Country(international_name=international_name, official_name=official_name, about=about, flag=filename, user=user)

        db.session.add(country)
        db.session.commit()

        return redirect(url_for("country.view", id=country.id))

    return render_template("country_editor.html", user=user, country=None)

@country_bp.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    country = Country.query.get_or_404(id)

    if country.user_id != user.id:
        return redirect(url_for("country.view", id=id))

    if request.method == "POST":
        country.official_name = request.form.get("official_name")
        country.international_name = request.form.get("international_name")
        country.about = request.form.get("about")

        flag = request.files.get("flag")
        if flag and flag.filename:
            filename = secure_filename(flag.filename)
            upload_folder = current_app.config["UPLOAD_FOLDER"]

            os.makedirs(upload_folder, exist_ok=True)
            flag.save(os.path.join(upload_folder, filename))

            country.flag = filename

        db.session.commit()

        return redirect(url_for("country.view", id=country.id))

    return render_template("country_editor.html", user=user, country=country)

@country_bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    country = Country.query.get_or_404(id)

    if country.user_id != user.id:
        return redirect(url_for("country.view", id=id))

    db.session.delete(country)
    db.session.commit()

    return redirect(url_for("main.home"))

@country_bp.route("/view/<int:id>")
def view(id):
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])

    country = Country.query.get_or_404(id)

    capital = (
        Locality.query
        .join(AdministrativeDivision)
        .filter(
            AdministrativeDivision.country_id == country.id,
            Locality.locality_class == "Capital"
        )
        .first()
    )

    population = sum([locality.population for locality in (
        Locality.query
        .join(AdministrativeDivision)
        .filter(
            AdministrativeDivision.country_id == country.id,
        )
    )])

    area = sum([ad.area for ad in AdministrativeDivision.query.filter_by(country_id=country.id)])

    creator = User.query.get(country.user_id)

    ads_amount = AdministrativeDivision.query.filter_by(country_id=country.id).count()

    return render_template("country_view.html", user=user, country=country, capital=capital, area=area, population=population, creator=creator, ads_amount=ads_amount)