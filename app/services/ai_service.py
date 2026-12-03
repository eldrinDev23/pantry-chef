import json, re, requests
from flask import current_app

URL = "https://router.huggingface.co/v1/chat/completions"
REQUIRED = {"title", "ingredients", "instructions", "preparation_time", "cooking_time"}

def build_prompt(ings, prefs):
    return (
        "You are a professional chef. Create ONE recipe using mainly these ingredients: "
        f"{', '.join(ings)}. Diet: {prefs['diet']}. Cuisine: {prefs['cuisine']}. "
        f"Max total time: {prefs['time']}. Difficulty: {prefs['difficulty']}. "
        "Use as few extra ingredients as possible (pantry staples only). Respond with ONLY valid JSON: "
        '{"title":str,"description":str,"ingredients":[{"name":str,"quantity":str}],'
        '"instructions":[str],"preparation_time":int,"cooking_time":int,"difficulty":str,'
        '"servings":int,"nutrition":{"calories":int,"protein_g":int,"carbs_g":int,"fat_g":int},'
        '"tags":[str]}'
    )

def validate(d):
    if not isinstance(d, dict) or not REQUIRED <= d.keys(): raise ValueError("missing fields")
    if not d["ingredients"] or not d["instructions"]: raise ValueError("empty recipe")
    d["ingredients"] = [i if isinstance(i, dict) else {"name": str(i), "quantity": ""} for i in d["ingredients"]]
    d["preparation_time"] = int(d["preparation_time"]); d["cooking_time"] = int(d["cooking_time"])
    return d

def generate_with_hf(ings, prefs):
    token = current_app.config["HF_API_TOKEN"]
    if not token: raise RuntimeError("HF_API_TOKEN not configured")
    r = requests.post(URL, headers={"Authorization": f"Bearer {token}"}, timeout=60, json={
        "model": current_app.config["HF_MODEL"], "max_tokens": 900, "temperature": 0.7,
        "messages": [{"role": "user", "content": build_prompt(ings, prefs)}]})
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    if not m: raise ValueError("no JSON in model output")
    return validate(json.loads(m.group(0)))

def fallback_recipe(ings, prefs):
    """Clearly-labelled template recipe used only when the AI model is unavailable."""
    main = ings[:4]
    return validate({
        "title": f"Simple {main[0].title()} Sauté", "description": "A basic pan-cooked dish built from your ingredients (template, not AI-written).",
        "ingredients": [{"name": i, "quantity": "as needed"} for i in main] + [{"name": "oil", "quantity": "2 tbsp"}, {"name": "salt", "quantity": "to taste"}],
        "instructions": ["Chop all ingredients into bite-sized pieces.", "Heat oil in a pan over medium heat.", f"Cook {', '.join(main)} in order of firmness until tender.", "Season with salt and serve hot."],
        "preparation_time": 10, "cooking_time": 15, "difficulty": prefs["difficulty"], "servings": 2,
        "nutrition": {"calories": 300, "protein_g": 8, "carbs_g": 30, "fat_g": 14}, "tags": ["quick"]})

def generate(ings, prefs):
    """Returns (recipe_dict, source) where source is 'ai' or 'fallback'."""
    try:
        return generate_with_hf(ings, prefs), "ai"
    except Exception as e:
        current_app.logger.warning("HF generation failed: %s", e)
        return fallback_recipe(ings, prefs), "fallback"
