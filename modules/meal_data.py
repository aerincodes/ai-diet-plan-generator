"""Meal library used by the built-in nutrition engine.

Each meal has base calories / macros for one standard serving and a set of
"contains" tags used for diet-type and allergy filtering:
    meat, fish, egg, dairy, gluten, nuts, soy
"""


def _m(name, items, kcal, p, c, f, contains=()):
    return {
        "name": name,
        "items": items,
        "calories": kcal,
        "protein_g": p,
        "carbs_g": c,
        "fat_g": f,
        "contains": set(contains),
    }


MEALS = {
    "breakfast": [
        _m("Vegetable poha with peanuts", "Flattened rice, peas, onion, curry leaves, peanuts, lemon", 330, 8, 55, 9, ["nuts"]),
        _m("Moong dal chilla with mint chutney", "Green gram pancakes, onion, tomato, mint-coriander chutney", 300, 16, 38, 8),
        _m("Oats porridge with banana & almonds", "Rolled oats cooked in milk, banana slices, almonds", 380, 14, 58, 11, ["dairy", "nuts", "gluten"]),
        _m("Vegetable upma", "Semolina, carrot, peas, beans, mustard seeds, curry leaves", 320, 8, 52, 9, ["gluten"]),
        _m("Masala omelette with multigrain toast", "2 eggs, onion, tomato, chilli, 2 slices multigrain bread", 360, 20, 30, 17, ["egg", "gluten"]),
        _m("Idli with sambar", "3 steamed rice-lentil idlis, vegetable sambar", 330, 11, 62, 4),
        _m("Tofu bhurji with roti", "Scrambled tofu, capsicum, onion, 1 whole-wheat roti", 340, 20, 28, 15, ["soy", "gluten"]),
        _m("Greek yogurt bowl with berries & chia", "Hung curd, mixed berries, chia seeds", 300, 20, 35, 8, ["dairy"]),
        _m("Besan vegetable chilla", "Gram-flour pancakes with spinach, onion and tomato", 310, 14, 36, 11),
        _m("Ragi dosa with coconut chutney", "Finger-millet dosa, coconut chutney", 320, 8, 50, 10),
    ],
    "mid_morning": [
        _m("Apple with peanut butter", "1 apple, 1 tbsp peanut butter", 190, 5, 26, 8, ["nuts"]),
        _m("Roasted chana", "40 g roasted Bengal gram", 150, 8, 24, 3),
        _m("Buttermilk & almonds", "1 glass chaas, 8 almonds", 160, 7, 8, 11, ["dairy", "nuts"]),
        _m("Seasonal fruit bowl", "Papaya, orange, guava", 120, 2, 29, 1),
        _m("Sprouts chaat", "Moong sprouts, onion, tomato, lemon, chaat masala", 160, 10, 25, 2),
        _m("Boiled eggs", "2 boiled eggs with pepper", 155, 13, 1, 11, ["egg"]),
        _m("Coconut water & banana", "1 glass coconut water, 1 banana", 150, 2, 36, 1),
        _m("Paneer cubes with cucumber", "50 g paneer, cucumber slices", 170, 10, 4, 13, ["dairy"]),
    ],
    "lunch": [
        _m("Rajma with brown rice & salad", "Kidney-bean curry, 1 cup brown rice, green salad", 520, 20, 88, 9),
        _m("Chicken curry with rotis & salad", "Home-style chicken curry, 2 whole-wheat rotis, salad", 560, 40, 52, 20, ["meat", "gluten"]),
        _m("Dal tadka, jeera rice & mixed veg", "Yellow dal, cumin rice, seasonal vegetable sabzi", 520, 18, 85, 12),
        _m("Paneer bhurji with rotis & raita", "Scrambled paneer, 2 rotis, cucumber raita", 560, 28, 50, 27, ["dairy", "gluten"]),
        _m("Grilled fish with quinoa & vegetables", "Grilled fish fillet, quinoa, sautéed vegetables", 500, 38, 45, 17, ["fish"]),
        _m("Chole with brown rice & salad", "Chickpea curry, 1 cup brown rice, onion-cucumber salad", 530, 19, 86, 11),
        _m("Tofu & vegetable stir-fry with rice", "Tofu, broccoli, capsicum, carrot, steamed rice", 500, 24, 68, 14, ["soy"]),
        _m("Egg curry with rotis", "2-egg curry, 2 whole-wheat rotis", 520, 24, 50, 24, ["egg", "gluten"]),
        _m("Vegetable khichdi with curd", "Rice-moong khichdi with vegetables, 1 bowl curd", 480, 18, 78, 10, ["dairy"]),
    ],
    "evening": [
        _m("Masala makhana", "30 g roasted fox nuts with spices", 130, 4, 20, 4),
        _m("Hummus with veggie sticks", "Chickpea hummus, carrot and cucumber sticks", 180, 6, 18, 9),
        _m("Green tea & whole-wheat rusks", "1 cup green tea, 2 rusks", 120, 3, 22, 2, ["gluten"]),
        _m("Peanut chaat", "Boiled peanuts, onion, tomato, lemon", 200, 9, 12, 14, ["nuts"]),
        _m("Greek yogurt with honey", "Hung curd with 1 tsp honey", 150, 12, 18, 3, ["dairy"]),
        _m("Roasted sweet potato wedges", "Sweet potato, olive oil, herbs", 140, 2, 30, 2),
        _m("Moong sprouts salad", "Sprouts, cucumber, tomato, lemon", 120, 8, 18, 1),
    ],
    "dinner": [
        _m("Grilled chicken with vegetables & roti", "Grilled chicken breast, sautéed vegetables, 1 roti", 450, 42, 30, 16, ["meat", "gluten"]),
        _m("Palak paneer with rotis", "Spinach-paneer curry, 2 whole-wheat rotis", 480, 22, 42, 24, ["dairy", "gluten"]),
        _m("Moong dal soup, veg stir-fry & rice", "Moong dal soup, stir-fried vegetables, 1 cup rice", 420, 18, 66, 8),
        _m("Fish curry with steamed rice", "Light coconut fish curry, 1 cup rice", 470, 32, 50, 14, ["fish"]),
        _m("Tofu tikka with quinoa salad", "Grilled tofu tikka, quinoa and vegetable salad", 440, 26, 42, 18, ["soy"]),
        _m("Vegetable daliya khichdi", "Broken-wheat khichdi with vegetables and moong", 400, 14, 68, 8, ["gluten"]),
        _m("Chana masala with bajra roti", "Chickpea masala, 2 pearl-millet rotis", 450, 18, 68, 12),
        _m("Egg bhurji with multigrain rotis", "Scrambled eggs with onion-tomato, 2 rotis", 430, 24, 40, 19, ["egg", "gluten"]),
        _m("Mixed dal with jeera rice & salad", "Mixed lentil dal, cumin rice, salad", 440, 18, 72, 9),
    ],
}

# Tags each diet type excludes.
DIET_EXCLUDES = {
    "non_veg": set(),
    "vegetarian": {"meat", "fish", "egg"},
    "vegan": {"meat", "fish", "egg", "dairy"},
    "gluten_free": {"gluten"},
    "dairy_free": {"dairy"},
}

# Words a user might type in "allergies" mapped to our tags.
ALLERGY_KEYWORDS = {
    "nuts": ["nut", "peanut", "almond", "cashew", "walnut", "pista"],
    "dairy": ["dairy", "milk", "lactose", "paneer", "curd", "yogurt", "yoghurt", "cheese", "butter", "ghee"],
    "egg": ["egg"],
    "soy": ["soy", "tofu"],
    "gluten": ["gluten", "wheat", "roti", "bread", "semolina", "suji", "rava", "oats"],
    "fish": ["fish", "seafood", "shellfish", "prawn", "shrimp"],
    "meat": ["meat", "chicken", "mutton", "beef", "pork"],
}
