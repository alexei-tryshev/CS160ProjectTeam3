import math
import re
from typing import Any, Dict, List, Optional, Tuple

DIETS = {
    "any": "No preference",
    "vegetarian": "Vegetarian",
    "vegan": "Vegan",
    "high_protein": "High protein",
}

MEAL_TYPES = {
    "breakfast": "Breakfast",
    "lunch": "Lunch",
    "dinner": "Dinner",
    "snack": "Snack",
}

RECIPE_COUNT = 3
DEFAULT_MEAL_CALORIES = 600      # used when the user has no meal plan yet
MIN_MEAL_CALORIES = 150          # never plan a meal smaller than this
MAX_INGREDIENTS_INPUT = 120      # characters allowed in "ingredients I have"
MIN_PORTION = 0.5                # smallest portion we will suggest
MACRO_FIELDS = ("calories", "protein_g", "carbs_g", "fat_g")

# Built-in recipes, used when no AI key is set or the AI call fails.
RECIPE_BOOK: List[Dict[str, Any]] = [
    {
        "name": "Berry protein overnight oats",
        "meal": "breakfast", "diets": ["vegetarian", "high_protein"], "minutes": 5,
        "calories": 410, "protein_g": 30, "carbs_g": 52, "fat_g": 9,
        "ingredients": ["1/2 cup rolled oats", "3/4 cup Greek yogurt", "1/2 cup milk", "1/2 cup mixed berries", "1 tsp honey"],
        "steps": ["Stir oats, yogurt, and milk together in a jar.", "Top with berries and honey.", "Cover and refrigerate overnight."],
    },
    {
        "name": "Spinach and feta egg scramble",
        "meal": "breakfast", "diets": ["vegetarian", "high_protein"], "minutes": 10,
        "calories": 340, "protein_g": 25, "carbs_g": 18, "fat_g": 19,
        "ingredients": ["3 eggs", "1 cup spinach", "2 tbsp feta", "1 slice whole-grain toast"],
        "steps": ["Wilt spinach in a nonstick pan.", "Add beaten eggs and stir until just set.", "Top with feta and serve with toast."],
    },
    {
        "name": "Peanut butter banana smoothie",
        "meal": "breakfast", "diets": ["vegan"], "minutes": 5,
        "calories": 390, "protein_g": 14, "carbs_g": 55, "fat_g": 15,
        "ingredients": ["1 banana", "1 tbsp peanut butter", "1 cup soy milk", "1/4 cup oats", "ice"],
        "steps": ["Add everything to a blender.", "Blend until smooth."],
    },
    {
        "name": "Chicken burrito bowl",
        "meal": "lunch", "diets": ["high_protein"], "minutes": 20,
        "calories": 560, "protein_g": 45, "carbs_g": 58, "fat_g": 14,
        "ingredients": ["5 oz chicken breast", "3/4 cup cooked rice", "1/2 cup black beans", "salsa", "lettuce", "lime"],
        "steps": ["Season and cook chicken, then slice.", "Layer rice, beans, and lettuce in a bowl.", "Top with chicken, salsa, and a squeeze of lime."],
    },
    {
        "name": "Chickpea quinoa salad",
        "meal": "lunch", "diets": ["vegan", "vegetarian"], "minutes": 15,
        "calories": 480, "protein_g": 18, "carbs_g": 62, "fat_g": 17,
        "ingredients": ["3/4 cup cooked quinoa", "1/2 cup chickpeas", "cucumber", "cherry tomatoes", "1 tbsp olive oil", "lemon juice"],
        "steps": ["Chop the vegetables.", "Toss everything with olive oil and lemon.", "Season with salt and pepper."],
    },
    {
        "name": "Turkey hummus wrap",
        "meal": "lunch", "diets": ["high_protein"], "minutes": 5,
        "calories": 430, "protein_g": 32, "carbs_g": 40, "fat_g": 15,
        "ingredients": ["1 whole-wheat tortilla", "4 oz sliced turkey", "2 tbsp hummus", "spinach", "bell pepper strips"],
        "steps": ["Spread hummus on the tortilla.", "Add turkey and vegetables.", "Roll up tightly and slice in half."],
    },
    {
        "name": "Salmon with roasted sweet potato",
        "meal": "dinner", "diets": ["high_protein"], "minutes": 30,
        "calories": 590, "protein_g": 40, "carbs_g": 45, "fat_g": 25,
        "ingredients": ["5 oz salmon fillet", "1 medium sweet potato", "1 cup broccoli", "1 tsp olive oil", "garlic powder"],
        "steps": ["Cube sweet potato and roast at 425°F for 15 minutes.", "Add salmon and broccoli to the pan.", "Roast 12 more minutes until salmon flakes."],
    },
    {
        "name": "Tofu vegetable stir-fry",
        "meal": "dinner", "diets": ["vegan", "vegetarian"], "minutes": 20,
        "calories": 500, "protein_g": 26, "carbs_g": 60, "fat_g": 17,
        "ingredients": ["6 oz firm tofu", "2 cups mixed vegetables", "3/4 cup cooked brown rice", "1 tbsp soy sauce", "1 tsp sesame oil"],
        "steps": ["Press and cube the tofu, then pan-fry until golden.", "Add vegetables and stir-fry 5 minutes.", "Add soy sauce and serve over rice."],
    },
    {
        "name": "Lean beef and veggie pasta",
        "meal": "dinner", "diets": ["high_protein"], "minutes": 25,
        "calories": 620, "protein_g": 42, "carbs_g": 70, "fat_g": 16,
        "ingredients": ["4 oz lean ground beef", "2 oz whole-wheat pasta", "1/2 cup marinara", "zucchini", "parmesan"],
        "steps": ["Boil pasta.", "Brown the beef with chopped zucchini.", "Stir in marinara, toss with pasta, and top with parmesan."],
    },
    {
        "name": "Cottage cheese fruit cup",
        "meal": "snack", "diets": ["vegetarian", "high_protein"], "minutes": 2,
        "calories": 200, "protein_g": 24, "carbs_g": 18, "fat_g": 3,
        "ingredients": ["1 cup low-fat cottage cheese", "1/2 cup pineapple"],
        "steps": ["Spoon cottage cheese into a bowl and top with pineapple."],
    },
    {
        "name": "Apple and almond butter",
        "meal": "snack", "diets": ["vegan", "vegetarian"], "minutes": 2,
        "calories": 190, "protein_g": 4, "carbs_g": 25, "fat_g": 9,
        "ingredients": ["1 apple", "1 tbsp almond butter"],
        "steps": ["Slice the apple and dip in almond butter."],
    },
    {
        "name": "Edamame with sea salt",
        "meal": "snack", "diets": ["vegan", "vegetarian", "high_protein"], "minutes": 5,
        "calories": 190, "protein_g": 17, "carbs_g": 14, "fat_g": 8,
        "ingredients": ["1 cup shelled edamame", "pinch of sea salt"],
        "steps": ["Microwave or boil edamame for 4 minutes.", "Sprinkle with salt."],
    },
]



def clean_options(form: Dict[str, Any]) -> Dict[str, str]:
    """Read the request form, falling back to safe defaults."""
    diet = form.get("diet", "any")
    meal = form.get("meal", "lunch")
    ingredients = " ".join(str(form.get("ingredients", "")).split())
    return {
        "diet": diet if diet in DIETS else "any",
        "meal": meal if meal in MEAL_TYPES else "lunch",
        "ingredients": ingredients[:MAX_INGREDIENTS_INPUT],
    }


def meal_budget(left: Optional[Dict[str, float]]) -> Dict[str, float]:
    """Calories and macros to aim for in one meal.

    With a meal plan we use what is left today; without one we use a
    standard single-meal budget.
    """
    if not left:
        return {"calories": DEFAULT_MEAL_CALORIES, "protein_g": 35, "carbs_g": 60, "fat_g": 20}
    budget = {key: max(float(left.get(key, 0)), 0) for key in MACRO_FIELDS}
    budget["calories"] = max(budget["calories"], MIN_MEAL_CALORIES)
    return budget


def ingredient_words(text: str) -> List[str]:
    """Split "chicken, rice and spinach" into ["chicken", "rice", "spinach"]."""
    parts = re.split(r",|;|\band\b", text.lower())
    return [part.strip() for part in parts if part.strip()]


def portion_for(recipe: Dict[str, Any], budget: Dict[str, float], goal: str = "") -> Optional[float]:
    """Portion size (in steps of 0.25) so the recipe fits the calorie budget.

    Returns None when even a half portion is too big.
    """
    calories = recipe["calories"]
    if calories > budget["calories"]:
        portion = math.floor(budget["calories"] / calories * 4) / 4
        return portion if portion >= MIN_PORTION else None
    if goal == "bulk" and calories * 1.5 <= budget["calories"]:
        return 1.5
    return 1.0


def scale_recipe(recipe: Dict[str, Any], portion: float) -> Dict[str, Any]:
    scaled = dict(recipe)
    for key in MACRO_FIELDS:
        scaled[key] = round(recipe[key] * portion)
    scaled["portion"] = portion
    return scaled


def score_recipe(
    recipe: Dict[str, Any],
    budget: Dict[str, float],
    options: Dict[str, str],
    goal: str = "",
) -> Tuple[int, List[str]]:
    """Score a (scaled) recipe from 0 to 99 and explain why."""
    score = 40
    reasons = []

    if recipe["meal"] == options["meal"]:
        score += 15
        reasons.append("Great for {}".format(MEAL_TYPES[options["meal"]].lower()))

    share = recipe["calories"] / budget["calories"]
    if 0.6 <= share <= 1.0:
        score += 15
        reasons.append("Fits your {} kcal budget".format(round(budget["calories"])))
    elif share < 0.6:
        score += 5
        reasons.append("Light option, leaves room for later")

    protein_per_100_kcal = recipe["protein_g"] * 100 / max(recipe["calories"], 1)
    if goal == "cut" and protein_per_100_kcal >= 7:
        score += 15
        reasons.append("High protein for your cut goal")
    elif goal == "bulk" and recipe["calories"] >= 500:
        score += 15
        reasons.append("Hearty meal for your bulk goal")
    elif goal == "maintain" and protein_per_100_kcal >= 5:
        score += 10
        reasons.append("Balanced macros for maintaining")
    elif not goal and protein_per_100_kcal >= 7:
        score += 10
        reasons.append("High in protein")

    have = ingredient_words(options.get("ingredients", ""))
    recipe_text = " ".join(recipe["ingredients"]).lower()
    matched = [word for word in have if word in recipe_text]
    if matched:
        score += min(len(matched) * 10, 20)
        reasons.append("Uses {} you have".format(", ".join(matched)))

    if recipe.get("minutes", 99) <= 10:
        score += 5
        reasons.append("Ready in {} min".format(recipe["minutes"]))

    if recipe.get("portion", 1.0) != 1.0:
        reasons.append("Portion adjusted to {:g}x".format(recipe["portion"]))

    return min(score, 99), reasons


def recommend_recipes(
    budget: Dict[str, float],
    options: Dict[str, str],
    goal: str = "",
) -> List[Dict[str, Any]]:
    """Top recipes for this user right now, best match first."""
    results = []
    for recipe in RECIPE_BOOK:
        if options["diet"] != "any" and options["diet"] not in recipe["diets"]:
            continue
        portion = portion_for(recipe, budget, goal)
        if portion is None:
            continue
        scaled = scale_recipe(recipe, portion)
        scaled["match"], scaled["reasons"] = score_recipe(scaled, budget, options, goal)
        results.append(scaled)

    results.sort(key=lambda r: (-r["match"], r["calories"]))
    return results[:RECIPE_COUNT]