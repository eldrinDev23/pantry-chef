import json
from ..models import Recipe
from .. import db

SUBS = {
    "butter": [("Olive oil", "Lighter flavour, less richness"), ("Coconut oil", "Adds mild sweetness; good for vegan dishes"), ("Ghee", "Nutty, richer; not dairy-free")],
    "milk": [("Oat milk", "Creamy, neutral"), ("Coconut milk", "Richer, sweeter")],
    "egg": [("Flax egg (1 tbsp flax + 3 tbsp water)", "Binds but won't puff"), ("Mashed banana", "Adds sweetness")],
    "rice": [("Quinoa", "Nuttier, more protein"), ("Cauliflower rice", "Low-carb, softer texture")],
    "chicken": [("Paneer", "Vegetarian; cooks faster"), ("Tofu", "Vegan; press well first")],
    "onion": [("Shallots", "Milder and sweeter"), ("Leeks", "Softer flavour")],
    "potato": [("Sweet potato", "Sweeter, cooks faster"), ("Cauliflower", "Low-carb, less starchy")],
    "tomato": [("Tomato paste + water", "More concentrated"), ("Red bell pepper", "Sweeter, less acidic")],
    "cream": [("Coconut cream", "Dairy-free, adds coconut taste"), ("Cashew paste", "Rich and neutral")],
    "flour": [("Rice flour", "Gluten-free, crisper"), ("Almond flour", "Keto-friendly, denser")],
}

def substitutions_for(names):
    out = []
    for n in names:
        for key, opts in SUBS.items():
            if key in n.lower():
                out.append({"ingredient": n, "options": [{"name": a, "effect": b} for a, b in opts]})
                break
    return out

def save_recipe(d, source):
    names = [i["name"] for i in d["ingredients"]]
    subs = d.get("substitutions") or substitutions_for(names)
    r = Recipe(title=d["title"], description=d.get("description", ""),
               ingredients=json.dumps(d["ingredients"]), instructions=json.dumps(d["instructions"]),
               preparation_time=d["preparation_time"], cooking_time=d["cooking_time"],
               difficulty=d.get("difficulty", "Easy"), servings=d.get("servings", 2),
               nutrition=json.dumps(d.get("nutrition", {})), substitutions=json.dumps(subs),
               source=source, tags=",".join(d.get("tags", [])))
    db.session.add(r); db.session.commit()
    return r
