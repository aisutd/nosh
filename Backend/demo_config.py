"""Demo-account settings used for the scripted blueberry-muffin walkthrough."""

DEMO_EMAILS = {"seannosh", "seannoshdemo@gmail.com"}
DEMO_INGREDIENTS = [
    "bananas",
    "blueberries",
    "flour",
    "sugar",
    "eggs",
    "milk",
    "butter",
    "baking powder",
    "blueberry pie filling",
]


def is_demo_account(current_user):
    """Return whether the authenticated user is the scripted demo account."""
    username = str((current_user or {}).get("username", "")).strip().lower()
    email = str((current_user or {}).get("email", "")).strip().lower()
    return username in DEMO_EMAILS or email in DEMO_EMAILS

DEMO_INVENTORY = {
    "banana": {"quantity": 6, "unit": "count"},
    "blueberry": {"quantity": 3, "unit": "cup"},
    "blueberry pie filling": {"quantity": 2, "unit": "cup"},
    "flour": {"quantity": 8, "unit": "cup"},
    "sugar": {"quantity": 4, "unit": "cup"},
    "egg": {"quantity": 12, "unit": "count"},
    "milk": {"quantity": 4, "unit": "cup"},
    "butter": {"quantity": 3, "unit": "cup"},
    "baking powder": {"quantity": 12, "unit": "tsp"},
}