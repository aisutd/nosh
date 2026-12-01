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
]


def is_demo_account(current_user):
    """Return whether the authenticated user is the scripted demo account."""
    username = str((current_user or {}).get("username", "")).strip().lower()
    email = str((current_user or {}).get("email", "")).strip().lower()
    return username in DEMO_EMAILS or email in DEMO_EMAILS
