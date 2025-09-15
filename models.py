from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    avatar = db.Column(db.String(200), nullable=True)

    countries = db.relationship("Country", backref="user", lazy=True)


class Country(db.Model):
    __tablename__ = "country"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    official_name = db.Column(db.String(200), nullable=False)
    international_name = db.Column(db.String(200), nullable=False)
    about = db.Column(db.String(2000), nullable=False)
    flag = db.Column(db.String(200), nullable=False)

    administrative_divisions = db.relationship("AdministrativeDivision", backref="country", lazy=True,
        cascade="all, delete-orphan")


class AdministrativeDivision(db.Model):
    __tablename__ = "administrative_division"

    id = db.Column(db.Integer, primary_key=True)
    country_id = db.Column(db.Integer, db.ForeignKey("country.id"), nullable=False)
    official_name = db.Column(db.String(200), nullable=False)
    about = db.Column(db.String(2000), nullable=False)
    flag = db.Column(db.String(200), nullable=False)
    area = db.Column(db.Integer, default=0, nullable=False)

    localities = db.relationship("Locality", backref="administrative_division", lazy=True,
        cascade="all, delete-orphan")


class Locality(db.Model):
    __tablename__ = "locality"

    id = db.Column(db.Integer, primary_key=True)
    administrativedivision_id = db.Column(
        db.Integer, db.ForeignKey("administrative_division.id"), nullable=False
    )
    locality_class = db.Column(db.String(50), nullable=False)
    official_name = db.Column(db.String(200), nullable=False)
    about = db.Column(db.String(2000), nullable=False)
    population = db.Column(db.Integer, default=0, nullable=False)
