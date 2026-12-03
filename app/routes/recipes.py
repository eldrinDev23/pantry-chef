from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from ..models import Recipe, Favourite, RecipeHistory
from ..services import ai_service, recipe_service
from .. import db

bp = Blueprint("recipes", __name__)
DIETS = ["Vegetarian", "Non-Vegetarian", "Vegan", "Keto", "Gluten-Free", "Dairy-Free"]
CUISINES = ["Any Cuisine", "Indian", "Kerala", "Chinese", "Italian", "Mexican", "Continental"]
TIMES = ["Under 15 minutes", "15–30 minutes", "30–60 minutes", "More than 60 minutes"]
LEVELS = ["Easy", "Medium", "Hard"]
SUGGESTED = ["Tomato", "Onion", "Potato", "Egg", "Rice", "Chicken", "Garlic", "Paneer", "Spinach", "Coconut"]

@bp.route("/dashboard")
@login_required
def dashboard():
    recent = (RecipeHistory.query.filter_by(user_id=current_user.id)
              .order_by(RecipeHistory.generated_at.desc()).limit(4).all())
    return render_template("dashboard.html", recent=recent, diets=DIETS, cuisines=CUISINES,
                           times=TIMES, levels=LEVELS, suggested=SUGGESTED)

@bp.route("/generate", methods=["POST"])
@login_required
def generate():
    ings = [i.strip()[:40] for i in request.form.getlist("ingredients") if i.strip()][:15]
    prefs = {"diet": request.form.get("diet", "Vegetarian"), "cuisine": request.form.get("cuisine", "Any Cuisine"),
             "time": request.form.get("time", TIMES[1]), "difficulty": request.form.get("difficulty", "Easy")}
    if not ings:
        flash("Add at least one ingredient.", "danger"); return redirect(url_for("recipes.dashboard"))
    if prefs["diet"] not in DIETS or prefs["cuisine"] not in CUISINES or prefs["time"] not in TIMES or prefs["difficulty"] not in LEVELS:
        abort(400)
    data, source = ai_service.generate(ings, prefs)
    r = recipe_service.save_recipe(data, source)
    db.session.add(RecipeHistory(user_id=current_user.id, recipe_id=r.id)); db.session.commit()
    if source == "fallback":
        flash("The AI model was unavailable, so this is a basic template recipe, not AI-generated.", "warning")
    return redirect(url_for("recipes.detail", rid=r.id))

@bp.route("/recipe/<int:rid>")
@login_required
def detail(rid):
    r = db.get_or_404(Recipe, rid)
    fav = Favourite.query.filter_by(user_id=current_user.id, recipe_id=rid).first() is not None
    return render_template("recipe.html", r=r, fav=fav)

@bp.route("/discover")
@login_required
def discover():
    q = Recipe.query.order_by(Recipe.created_at.desc())
    sections = {
        "Recently generated": q.limit(6).all(),
        "Quick meals": [r for r in q.limit(60) if r.total_time <= 30][:6],
        "Healthy": [r for r in q.limit(60) if (r.data("nutrition") or {}).get("calories", 999) <= 400][:6],
        "Budget-friendly": [r for r in q.limit(60) if len(r.data("ingredients") or []) <= 6][:6],
        "Popular": _popular(),
    }
    return render_template("discover.html", sections=sections)

def _popular():
    from sqlalchemy import func
    rows = (db.session.query(Favourite.recipe_id, func.count(Favourite.id).label("n"))
            .group_by(Favourite.recipe_id).order_by(func.count(Favourite.id).desc()).limit(6).all())
    return [db.session.get(Recipe, rid) for rid, _ in rows]
