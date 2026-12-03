from flask import Blueprint, render_template, redirect, url_for, request, abort
from flask_login import login_required, current_user
from ..models import RecipeHistory, Recipe
from .. import db

bp = Blueprint("history", __name__, url_prefix="/history")

@bp.route("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    query = RecipeHistory.query.filter_by(user_id=current_user.id).join(Recipe)
    if q: query = query.filter(Recipe.title.ilike(f"%{q}%") | Recipe.ingredients.ilike(f"%{q}%"))
    rows = query.order_by(RecipeHistory.generated_at.desc()).all()
    return render_template("list.html", title="Recipe history", items=[h.recipe for h in rows], hist=rows,
                           search=True, q=q, empty="No recipes found. Generate one from your dashboard.")

@bp.route("/delete/<int:hid>", methods=["POST"])
@login_required
def delete(hid):
    h = db.get_or_404(RecipeHistory, hid)
    if h.user_id != current_user.id: abort(403)
    db.session.delete(h); db.session.commit()
    return redirect(url_for("history.index"))
