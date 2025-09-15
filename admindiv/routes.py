import os

from flask import Blueprint, render_template, redirect, url_for, request, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import User, db, AdministrativeDivision, Country, Locality

admindiv_bp = Blueprint("admindiv", __name__)

@admindiv_bp.route("/list/<int:id>")
def list(id):
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])

    country = Country.query.get_or_404(id)
    admindivs = AdministrativeDivision.query.filter_by(country_id=country.id).all()

    return render_template("admindiv_list.html", admindivs=admindivs, country=country, user=user)

@admindiv_bp.route("/create/<int:country_id>", methods=["GET", "POST"])
def create(country_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    country = Country.query.get_or_404(country_id)

    if request.method == "POST":
        official_name = request.form.get("official_name")
        about = request.form.get("about")
        area = request.form.get("area")

        flag = request.files["flag"]
        if not flag:
            return render_template("admindiv_editor.html", user=user, country=None)
        filename = secure_filename(flag.filename)
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)
        flag.save(os.path.join(upload_folder, filename))

        admindiv = AdministrativeDivision(official_name=official_name, about=about, flag=filename, country=country, area=area)

        db.session.add(admindiv)
        db.session.commit()

        return redirect(url_for("admindiv.view", id=admindiv.id))

    return render_template("admindiv_editor.html", admindiv=None)

@admindiv_bp.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    admindiv = AdministrativeDivision.query.get_or_404(id)
    country = Country.query.get_or_404(admindiv.country_id)

    if country.user_id != user.id:
        return redirect(url_for("admindiv.view", id=id))

    if request.method == "POST":
        admindiv.official_name = request.form.get("official_name")
        admindiv.about = request.form.get("about")
        admindiv.area = int(request.form.get("area"))

        flag = request.files.get("flag")
        if flag and flag.filename:
            filename = secure_filename(flag.filename)
            upload_folder = current_app.config["UPLOAD_FOLDER"]

            os.makedirs(upload_folder, exist_ok=True)
            flag.save(os.path.join(upload_folder, filename))

            admindiv.flag = filename

        db.session.commit()

        return redirect(url_for("admindiv.view", id=admindiv.id))

    return render_template("admindiv_editor.html", user=user, admindiv=admindiv)

@admindiv_bp.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user = User.query.get(session["user_id"])
    if not user:
        return redirect(url_for("auth.login"))

    admindiv = AdministrativeDivision.query.get_or_404(id)
    country = Country.query.get(admindiv.country_id)

    if country.user_id != user.id:
        return redirect(url_for("admindiv.view", id=id))

    db.session.delete(admindiv)
    db.session.commit()

    return redirect(url_for("admindiv.list", id=country.id))

@admindiv_bp.route("/view/<int:id>")
def view(id):
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])

    admindiv = AdministrativeDivision.query.get_or_404(id)
    country = admindiv.country

    center_ad = Locality.query.filter_by(administrativedivision_id=admindiv.id, locality_class="Administrative Center").first()

    locs_amount = Locality.query.filter_by(administrativedivision_id=admindiv.id).count()
    population = sum([locality.population for locality in Locality.query.filter_by(administrativedivision_id=admindiv.id)])

    return render_template("admindiv_view.html", admindiv=admindiv, country=country, user=user, center_ad=center_ad, locs_amount=locs_amount, population=population)
