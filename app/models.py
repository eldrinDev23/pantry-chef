import json
from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from . import db, login_manager

def now(): return datetime.now(timezone.utc)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=now)
    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)

class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    ingredients = db.Column(db.Text)      # JSON list of {name, quantity}
    instructions = db.Column(db.Text)     # JSON list of strings
    preparation_time = db.Column(db.Integer)
    cooking_time = db.Column(db.Integer)
    difficulty = db.Column(db.String(20))
    servings = db.Column(db.Integer)
    nutrition = db.Column(db.Text)        # JSON
    substitutions = db.Column(db.Text)    # JSON list
    source = db.Column(db.String(20), default="ai")   # "ai" or "fallback"
    tags = db.Column(db.String(200), default="")
    created_at = db.Column(db.DateTime, default=now)
    def data(self, f): return json.loads(getattr(self, f) or "null")
    @property
    def total_time(self): return (self.preparation_time or 0) + (self.cooking_time or 0)

class Favourite(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipe.id"), nullable=False)
    recipe = db.relationship("Recipe")
    __table_args__ = (db.UniqueConstraint("user_id", "recipe_id"),)

class RecipeHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipe.id"), nullable=False)
    generated_at = db.Column(db.DateTime, default=now)
    recipe = db.relationship("Recipe")

@login_manager.user_loader
def load_user(uid): return db.session.get(User, int(uid))
