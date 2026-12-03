from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_required, current_user
from ..models import Favourite, Recipe
from .. import db

bp = Blueprint("favourites", __name__, url_prefix="/favourites")

@bp.route("/")
@login_required
def index():
    favs = Favourite.query.filter_by(user_id=current_user.id).order_by(Favourite.id.desc()).all()
    return render_template("list.html", title="Saved recipes", items=[f.recipe for f in favs],
                           empty="Nothing saved yet. Open a recipe and choose Save.")

@bp.route("/toggle/<int:rid>", methods=["POST"])
@login_required
def toggle(rid):
    db.get_or_404(Recipe, rid)
    f = Favourite.query.filter_by(user_id=current_user.id, recipe_id=rid).first()
    if f: db.session.delete(f)
    else: db.session.add(Favourite(user_id=current_user.id, recipe_id=rid))
    db.session.commit()
    return redirect(request.referrer or url_for("favourites.index"))
