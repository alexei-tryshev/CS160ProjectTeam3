import unittest
from datetime import date

from app import create_app
from recipes import (
    clean_options,
    ingredient_words,
    meal_budget,
    portion_for,
    recommend_recipes,
    score_recipe,
)
from tests.auth_helpers import log_in

TODAY = date.today().isoformat()
LUNCH = {"diet": "any", "meal": "lunch", "ingredients": ""}


def recipe(**changes):
    base = {
        "name": "Test bowl", "meal": "lunch", "diets": [], "minutes": 20,
        "calories": 500, "protein_g": 40, "carbs_g": 50, "fat_g": 10,
        "ingredients": ["chicken breast", "rice"], "steps": ["Cook."], "portion": 1.0,
    }
    base.update(changes)
    return base


class RecommenderTestCase(unittest.TestCase):
    def test_clean_options_defaults_bad_values(self):
        options = clean_options({"diet": "pizza-only", "meal": "brunch", "ingredients": "  rice   beans "})
        self.assertEqual(options, {"diet": "any", "meal": "lunch", "ingredients": "rice beans"})

    def test_budget_without_plan_uses_default_meal(self):
        self.assertEqual(meal_budget(None)["calories"], 600)

    def test_budget_never_below_minimum(self):
        budget = meal_budget({"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0})
        self.assertEqual(budget["calories"], 150)

    def test_ingredient_words(self):
        self.assertEqual(ingredient_words("Chicken, rice and spinach"), ["chicken", "rice", "spinach"])

    def test_portion_shrinks_to_fit_budget(self):
        self.assertEqual(portion_for(recipe(calories=600), {"calories": 450}), 0.75)
        self.assertEqual(portion_for(recipe(calories=600), {"calories": 200}), None)
        self.assertEqual(portion_for(recipe(calories=300), {"calories": 600}), 1.0)
        self.assertEqual(portion_for(recipe(calories=300), {"calories": 600}, "bulk"), 1.5)

    def test_score_rewards_goal_and_ingredients(self):
        options = dict(LUNCH, ingredients="chicken")
        cut_score, reasons = score_recipe(recipe(), {"calories": 600}, options, "cut")
        plain_score, _ = score_recipe(recipe(), {"calories": 600}, LUNCH, "")
        self.assertGreater(cut_score, plain_score)
        self.assertIn("High protein for your cut goal", reasons)
        self.assertIn("Uses chicken you have", reasons)

    def test_score_never_above_99(self):
        score, _ = score_recipe(recipe(minutes=5), {"calories": 600}, dict(LUNCH, ingredients="chicken, rice"), "cut")
        self.assertLessEqual(score, 99)

    def test_recommend_respects_diet_and_budget(self):
        picks = recommend_recipes({"calories": 450}, {"diet": "vegan", "meal": "snack", "ingredients": ""})
        self.assertTrue(picks)
        for pick in picks:
            self.assertIn("vegan", pick["diets"])
            self.assertLessEqual(pick["calories"], 450)

    def test_recommend_puts_ingredient_match_first(self):
        picks = recommend_recipes(meal_budget(None), dict(LUNCH, ingredients="chicken, rice"), "cut")
        self.assertEqual(picks[0]["name"], "Chicken burrito bowl")
        self.assertGreaterEqual(picks[0]["match"], picks[-1]["match"])

    def test_recommend_returns_nothing_when_budget_too_small(self):
        self.assertEqual(recommend_recipes({"calories": 50}, LUNCH), [])


class RecipesPageTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "USE_MEMORY_DB": True, "SECRET_KEY": "test"})
        self.client = self.app.test_client()
        self.repo = self.app.extensions["repository"]
        self.user_id = log_in(self.client, self.repo)

    def test_requires_login(self):
        response = self.app.test_client().get("/recipes")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/auth/login", response.headers["Location"])

    def test_page_shows_form_and_budget(self):
        body = self.client.get("/recipes").get_data(as_text=True)
        self.assertIn("Find my recipes", body)
        self.assertIn("600 kcal", body)

    def test_results_show_match_and_reasons(self):
        body = self.client.post(
            "/recipes", data={"meal": "dinner", "diet": "vegan", "ingredients": "tofu"}
        ).get_data(as_text=True)
        self.assertIn("Tofu vegetable stir-fry", body)
        self.assertIn("% match", body)
        self.assertIn("Uses tofu you have", body)

    def test_budget_uses_meal_plan(self):
        self.client.post("/meal-plan", data={"goal": "maintain", "activity": "moderate", "weight_lb": "150"})
        self.repo.add_entry("nutrition", self.user_id, {
            "food": "Oatmeal", "calories": 250.0, "protein_g": 20.0,
            "carbs_g": 30.0, "fat_g": 5.0, "date": TODAY,
        })
        body = self.client.get("/recipes").get_data(as_text=True)
        self.assertIn("2000 kcal", body)  # 2250 target - 250 eaten

    def test_log_recipe_saves_nutrition_entry(self):
        response = self.client.post("/recipes/log", data={
            "food": "Chicken burrito bowl", "calories": "560",
            "protein_g": "45", "carbs_g": "58", "fat_g": "14",
        })
        self.assertEqual(response.status_code, 302)
        entries = self.repo.list_entries("nutrition", self.user_id)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["data"]["food"], "Chicken burrito bowl")
        self.assertEqual(entries[0]["date"], TODAY)

    def test_log_recipe_rejects_bad_numbers(self):
        response = self.client.post("/recipes/log", data={
            "food": "Bad", "calories": "lots", "protein_g": "1", "carbs_g": "1", "fat_g": "1",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.repo.list_entries("nutrition", self.user_id), [])


if __name__ == "__main__":
    unittest.main()