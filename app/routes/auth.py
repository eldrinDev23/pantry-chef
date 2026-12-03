from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from ..models import User
from .. import db

bp = Blueprint("auth", __name__)

class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(3, 40)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128)])
    confirm = PasswordField("Confirm password", validators=[EqualTo("password", "Passwords must match")])
    def validate_username(self, f):
        if User.query.filter_by(username=f.data).first(): raise ValidationError("Username is taken")
    def validate_email(self, f):
        if User.query.filter_by(email=f.data.lower()).first(): raise ValidationError("Email is already registered")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])

@bp.route("/")
def landing():
    if current_user.is_authenticated: return redirect(url_for("recipes.dashboard"))
    return render_template("landing.html")

@bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        u = User(username=form.username.data.strip(), email=form.email.data.lower())
        u.set_password(form.password.data); db.session.add(u); db.session.commit()
        login_user(u); return redirect(url_for("recipes.dashboard"))
    return render_template("auth.html", form=form, title="Create your account", cta="Create account")

@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        u = User.query.filter_by(email=form.email.data.lower()).first()
        if u and u.check_password(form.password.data):
            login_user(u)
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("recipes.dashboard"))
        flash("Email or password is incorrect.", "danger")
    return render_template("auth.html", form=form, title="Welcome back", cta="Log in")

@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user(); return redirect(url_for("auth.landing"))

@bp.route("/profile")
@login_required
def profile():
    return render_template("profile.html")
