from flask import Blueprint, render_template, redirect, url_for, session

from models import User, Country

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def home():
    user = None
    if "user_id" in session:
        user = User.query.get(session["user_id"])

    countries = Country.query.all()

    return render_template("home.html", user=user, countries=countries)
