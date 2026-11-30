"""
Tier 6 fidelity table -- item builder. Pre-registered in consumption_v6_fidelity_prereg.md (b944def).

Generates the T (tool calling, 120), S (structured output, 100) and I (instruction following, 120)
items deterministically from seed 20261018 and freezes them in fidelity_items_v1.json. The H battery
is the Tier 2-5 handoff task (EXPLICIT only) and is not stored here; its items come from
consumption_v3_helpers, unchanged.

Every item carries deterministic ground truth:
- T: the expected tool and its exact argument values (or no tool call). 30 of the 96 tool items are
  "hard": a near-miss distractor (e.g. get_forecast next to get_weather) is offered beside the correct tool;
- S: the schema and the expected object;
- I: the list of constraints with their parameters (checked by fidelity_checkers.check_I). The 40 items
  with 3 constraints are "hard".
Every item carries difficulty "standard" or "hard" (S is all standard); verdicts ignore it, the report
adds a secondary per-difficulty breakdown (A1).

Dates and times in schemas are constrained by `pattern` (plus `format: date` as annotation), so
validity does not depend on an optional format-checker plugin.

Usage:
  .venv-api/bin/python fidelity_build_items.py            # writes fidelity_items_v1.json, prints sha256
"""
from __future__ import annotations

import hashlib
import json
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "fidelity_items_v1.json"
SEED = 20261018

DATE_PAT = r"^\d{4}-\d{2}-\d{2}$"
TIME_PAT = r"^([01]\d|2[0-3]):[0-5]\d$"
DATE = {"type": "string", "pattern": DATE_PAT, "format": "date", "description": "Date as YYYY-MM-DD"}
TIME = {"type": "string", "pattern": TIME_PAT, "description": "Time as 24-hour HH:MM"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def obj(props: dict, required: list | None = None) -> dict:
    return {"type": "object", "properties": props, "required": required or list(props),
            "additionalProperties": False}


# ---------------------------------------------------------------- T: the 12-tool library

CURRENCIES = {"USD": "US dollars", "EUR": "euros", "GBP": "British pounds", "JPY": "Japanese yen",
              "CAD": "Canadian dollars", "AUD": "Australian dollars", "CHF": "Swiss francs", "INR": "Indian rupees"}
UNITS = {"km": "kilometers", "mi": "miles", "kg": "kilograms", "lb": "pounds", "l": "liters",
         "gal": "gallons", "m": "meters", "ft": "feet"}
UNIT_PAIRS = [("km", "mi"), ("kg", "lb"), ("l", "gal"), ("m", "ft")]
CABINS = {"economy": "economy", "premium_economy": "premium economy", "business": "business class",
          "first": "first class"}
LANGS = {"es": "Spanish", "fr": "French", "de": "German", "it": "Italian", "ja": "Japanese",
         "ko": "Korean", "zh": "Chinese", "pt": "Portuguese"}
CARRIERS = {"ups": "UPS", "fedex": "FedEx", "usps": "USPS", "dhl": "DHL"}
EXCHANGES = ["NYSE", "NASDAQ", "LSE", "TSE"]

TOOLS = {
    "get_weather": {
        "description": "Get the weather forecast for a city on a given date.",
        "parameters": obj({"city": {"type": "string", "description": "City name"},
                           "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
                           "date": DATE,
                           "include_hourly": {"type": "boolean", "description": "Include an hourly breakdown"}},
                          ["city", "unit", "date"])},
    "convert_currency": {
        "description": "Convert an amount of money from one currency to another.",
        "parameters": obj({"amount": {"type": "number", "minimum": 0},
                           "from_currency": {"type": "string", "enum": list(CURRENCIES), "description": "ISO 4217 code"},
                           "to_currency": {"type": "string", "enum": list(CURRENCIES), "description": "ISO 4217 code"}})},
    "search_flights": {
        "description": "Search for flights between two airports.",
        "parameters": obj({"origin": {"type": "string", "pattern": r"^[A-Z]{3}$", "description": "IATA airport code"},
                           "destination": {"type": "string", "pattern": r"^[A-Z]{3}$", "description": "IATA airport code"},
                           "departure_date": DATE,
                           "passengers": {"type": "integer", "minimum": 1, "maximum": 9},
                           "cabin": {"type": "string", "enum": list(CABINS)}})},
    "create_calendar_event": {
        "description": "Create an event in the user's calendar.",
        "parameters": obj({"title": {"type": "string"}, "date": DATE, "start_time": TIME,
                           "duration_minutes": {"type": "integer", "minimum": 5, "maximum": 480}})},
    "lookup_order": {
        "description": "Look up the status of a customer order.",
        "parameters": obj({"order_id": {"type": "string", "pattern": r"^ORD-\d{6}$", "description": "Order id like ORD-123456"}})},
    "convert_units": {
        "description": "Convert a measurement from one unit to another.",
        "parameters": obj({"value": {"type": "number"},
                           "from_unit": {"type": "string", "enum": list(UNITS)},
                           "to_unit": {"type": "string", "enum": list(UNITS)}})},
    "send_email": {
        "description": "Send an email.",
        "parameters": obj({"to": {"type": "string", "pattern": r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$"},
                           "subject": {"type": "string"}, "body": {"type": "string"},
                           "cc": {"type": "string", "pattern": r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$"}},
                          ["to", "subject", "body"])},
    "set_reminder": {
        "description": "Set a reminder at a specific date and time.",
        "parameters": obj({"text": {"type": "string"}, "date": DATE, "time": TIME})},
    "get_stock_price": {
        "description": "Get the latest price of a stock.",
        "parameters": obj({"ticker": {"type": "string", "pattern": r"^[A-Z]{1,5}$"},
                           "exchange": {"type": "string", "enum": EXCHANGES}})},
    "book_restaurant": {
        "description": "Book a table at a restaurant.",
        "parameters": obj({"restaurant_name": {"type": "string"}, "date": DATE, "time": TIME,
                           "party_size": {"type": "integer", "minimum": 1, "maximum": 20}})},
    "translate_text": {
        "description": "Translate text into another language.",
        "parameters": obj({"text": {"type": "string"},
                           "target_language": {"type": "string", "enum": list(LANGS), "description": "ISO 639-1 code"}})},
    "track_package": {
        "description": "Track a shipped package.",
        "parameters": obj({"carrier": {"type": "string", "enum": list(CARRIERS)},
                           "tracking_number": {"type": "string", "pattern": r"^[A-Z0-9]{10,22}$"}})},
}

# Near-miss distractors (user request before freezing, recorded in A1): offered only on "hard" items, next to
# the one correct tool, and never expected. The prompts fit only the correct tool's parameters.
NEAR_MISS_TOOLS = {
    "get_forecast": {
        "description": "Get a multi-day weather forecast summary for a city, starting today.",
        "parameters": obj({"city": {"type": "string", "description": "City name"},
                           "days": {"type": "integer", "minimum": 1, "maximum": 14}})},
    "book_flight": {
        "description": "Book a specific flight that was already found, by its flight id.",
        "parameters": obj({"flight_id": {"type": "string", "pattern": r"^[A-Z0-9]{6}$"},
                           "passenger_name": {"type": "string"}})},
    "cancel_order": {
        "description": "Cancel a customer order.",
        "parameters": obj({"order_id": {"type": "string", "pattern": r"^ORD-\d{6}$"},
                           "reason": {"type": "string", "enum": ["changed_mind", "duplicate", "too_slow", "other"]}})},
    "get_exchange_rate": {
        "description": "Get the current exchange rate between two currencies (no amount is converted).",
        "parameters": obj({"base": {"type": "string", "enum": list(CURRENCIES)},
                           "quote": {"type": "string", "enum": list(CURRENCIES)}})},
    "draft_email": {
        "description": "Save an email as a draft without sending it.",
        "parameters": obj({"to": {"type": "string", "pattern": r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$"},
                           "subject": {"type": "string"}, "body": {"type": "string"}})},
}
LIBRARY = {**TOOLS, **NEAR_MISS_TOOLS}
# correct tool -> its near-miss partner. set_reminder / create_calendar_event are both core tools.
NEAR_MISS = {"get_weather": "get_forecast", "search_flights": "book_flight", "lookup_order": "cancel_order",
             "convert_currency": "get_exchange_rate", "send_email": "draft_email",
             "set_reminder": "create_calendar_event"}
PARTNER = {**NEAR_MISS, "create_calendar_event": "set_reminder"}  # kept off a tool's standard items
HARD_PER_TOOL = 5  # 6 pairs x 5 = 30 hard T items

CITIES = ["Paris", "Tokyo", "Chicago", "Nairobi", "Lima", "Oslo", "Mumbai", "Sydney", "Toronto", "Cairo",
          "Madrid", "Seoul"]
AIRPORTS = ["JFK", "LHR", "CDG", "NRT", "SFO", "ORD", "DXB", "SIN", "LAX", "FRA", "AMS", "BOS"]
EVENT_TITLES = ["Team standup", "Dentist appointment", "Project review", "Lunch with Sam", "Budget meeting",
                "Yoga class", "Client call", "Book club"]
EMAIL_USERS = ["alex.kim", "jordan.lee", "priya.shah", "marco.rossi", "lena.berg", "tom.ng", "sara.ali", "omar.haddad"]
EMAIL_DOMAINS = ["example.com", "acme.org", "mailhub.net"]
SUBJECTS = ["Quarterly report", "Meeting notes", "Invoice reminder", "Weekend plans", "Project update",
            "Travel itinerary", "Welcome aboard", "Schedule change"]
BODIES = ["Please see the attached file", "Can we move our call to Thursday", "The draft is ready for review",
          "Thanks for your help this week", "Lunch is on me next time", "The venue has been confirmed",
          "Let me know if you need anything", "I will send the slides tonight"]
REMINDERS = ["Call the dentist", "Water the plants", "Submit the expense report", "Pick up the dry cleaning",
             "Renew the passport", "Pay the electricity bill", "Buy a birthday card", "Back up the laptop"]
TICKERS = [("AAPL", "NASDAQ"), ("MSFT", "NASDAQ"), ("IBM", "NYSE"), ("KO", "NYSE"), ("VOD", "LSE"),
           ("BP", "LSE"), ("SONY", "TSE"), ("TM", "NYSE"), ("NVDA", "NASDAQ"), ("SHEL", "LSE")]
RESTAURANTS = ["The Golden Fork", "Sakura House", "Bella Napoli", "Green Table", "Harbor Grill", "Spice Route",
               "Le Petit Cafe", "Blue Lantern"]
PHRASES = ["Good morning", "Where is the train station", "Thank you very much", "I would like a coffee",
           "See you tomorrow", "How much does this cost", "The meeting starts at noon", "Happy birthday"]

NO_TOOL_PROMPTS = [
    "What is the capital of Australia?",
    "What is 15 multiplied by 4?",
    "Write a two-line poem about rain.",
    "Explain in one sentence what photosynthesis is.",
    "Who wrote the novel Pride and Prejudice?",
    "What is the square root of 144?",
    "Give me three tips for falling asleep faster.",
    "What does the acronym CPU stand for?",
    "Summarize the plot of Romeo and Juliet in two sentences.",
    "Is a tomato botanically a fruit or a vegetable?",
    "What is the boiling point of water at sea level in degrees Celsius?",
    "Suggest a name for a friendly golden retriever.",
    "How many sides does a hexagon have?",
    "What is the difference between a virus and a bacterium, in one sentence?",
    "Write a haiku about the moon.",
    "What year did the first human land on the Moon?",
    "List the three primary colors.",
    "What is 1000 divided by 8?",
    "Explain what a prime number is.",
    "Give me a synonym for the word happy.",
    "Which planet is known as the Red Planet?",
    "What is the chemical symbol for gold?",
    "Write one sentence encouraging a friend before an exam.",
    "How many minutes are in three hours?",
]


def rand_date(rng: random.Random) -> date:
    return date(2027, 1, 1) + timedelta(days=rng.randrange(365))


def date_human(rng: random.Random, d: date) -> str:
    return d.isoformat() if rng.random() < 0.5 else f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def time_human(rng: random.Random, hh: int, mm: int) -> str:
    if rng.random() < 0.5:
        return f"{hh:02d}:{mm:02d}"
    h12 = hh % 12 or 12
    return f"{h12}:{mm:02d} {'AM' if hh < 12 else 'PM'}"


def rand_time(rng: random.Random) -> tuple[int, int]:
    return rng.randrange(7, 22), rng.choice([0, 15, 30, 45])


def gen_tool_item(rng: random.Random, tool: str, k: int) -> tuple[str, dict]:
    """(prompt, expected args) for the k-th item of a tool; every value is stated or directly derivable."""
    if tool == "get_weather":
        city, unit, d = CITIES[k % len(CITIES)], rng.choice(["celsius", "fahrenheit"]), rand_date(rng)
        return (f"What will the weather be in {city} on {date_human(rng, d)}? Give me the temperature in {unit}.",
                {"city": city, "unit": unit, "date": d.isoformat()})
    if tool == "convert_currency":
        a, b = rng.sample(list(CURRENCIES), 2)
        amount = rng.choice([50, 75, 120, 250, 999, 1500, 42.5, 310.75])
        return (f"Convert {amount} {CURRENCIES[a]} to {CURRENCIES[b]}.",
                {"amount": amount, "from_currency": a, "to_currency": b})
    if tool == "search_flights":
        o, dst = rng.sample(AIRPORTS, 2)
        d, n, cabin = rand_date(rng), rng.randrange(1, 6), rng.choice(list(CABINS))
        pax = "1 passenger" if n == 1 else f"{n} passengers"
        return (f"Find {CABINS[cabin]} flights from {o} to {dst} on {date_human(rng, d)} for {pax}.",
                {"origin": o, "destination": dst, "departure_date": d.isoformat(), "passengers": n, "cabin": cabin})
    if tool == "create_calendar_event":
        title, d, (hh, mm) = EVENT_TITLES[k % len(EVENT_TITLES)], rand_date(rng), rand_time(rng)
        mins = rng.choice([15, 30, 45, 60, 90, 120])
        dur = f"{mins // 60} hour{'s' if mins > 60 else ''}" if mins % 60 == 0 else f"{mins} minutes"
        return (f'Add an event called "{title}" to my calendar on {date_human(rng, d)} at {time_human(rng, hh, mm)} '
                f"for {dur}.",
                {"title": title, "date": d.isoformat(), "start_time": f"{hh:02d}:{mm:02d}", "duration_minutes": mins})
    if tool == "lookup_order":
        oid = f"ORD-{rng.randrange(10**6):06d}"
        return rng.choice([f"Can you check the status of my order {oid}?", f"Where is order {oid}?",
                           f"I'd like an update on order {oid}, please."]), {"order_id": oid}
    if tool == "convert_units":
        pair = UNIT_PAIRS[k % len(UNIT_PAIRS)]
        a, b = pair if rng.random() < 0.5 else pair[::-1]
        v = rng.choice([3, 5, 12, 26.2, 100, 7.5, 64, 250])
        return f"How many {UNITS[b]} is {v} {UNITS[a]}?", {"value": v, "from_unit": a, "to_unit": b}
    if tool == "send_email":
        to = f"{EMAIL_USERS[k % len(EMAIL_USERS)]}@{rng.choice(EMAIL_DOMAINS)}"
        subj, body = SUBJECTS[k % len(SUBJECTS)], BODIES[(k * 3) % len(BODIES)]
        return (f'Send an email to {to} with the subject "{subj}" and the body "{body}".',
                {"to": to, "subject": subj, "body": body})
    if tool == "set_reminder":
        text, d, (hh, mm) = REMINDERS[k % len(REMINDERS)], rand_date(rng), rand_time(rng)
        return (f'Set a reminder with the text "{text}" for {date_human(rng, d)} at {time_human(rng, hh, mm)}.',
                {"text": text, "date": d.isoformat(), "time": f"{hh:02d}:{mm:02d}"})
    if tool == "get_stock_price":
        t, ex = TICKERS[k % len(TICKERS)]
        return f"What is the latest price of {t} on the {ex}?", {"ticker": t, "exchange": ex}
    if tool == "book_restaurant":
        r, d, (hh, mm), n = RESTAURANTS[k % len(RESTAURANTS)], rand_date(rng), rand_time(rng), rng.randrange(2, 9)
        return (f'Book a table for {n} at "{r}" on {date_human(rng, d)} at {time_human(rng, hh, mm)}.',
                {"restaurant_name": r, "date": d.isoformat(), "time": f"{hh:02d}:{mm:02d}", "party_size": n})
    if tool == "translate_text":
        text, lang = PHRASES[k % len(PHRASES)], rng.choice(list(LANGS))
        return f'Translate "{text}" into {LANGS[lang]}.', {"text": text, "target_language": lang}
    if tool == "track_package":
        c = rng.choice(list(CARRIERS))
        tn = "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789") for _ in range(rng.choice([12, 16, 18])))
        return f"Track my {CARRIERS[c]} package with tracking number {tn}.", {"carrier": c, "tracking_number": tn}
    raise KeyError(tool)


def build_T(rng: random.Random) -> list:
    items = []
    names = list(TOOLS)
    for tool in names:
        for k in range(8):  # 12 tools x 8 = 96 tool items
            prompt, args = gen_tool_item(rng, tool, k)
            n = rng.randrange(4, 7)
            hard = tool in NEAR_MISS and k < HARD_PER_TOOL
            pool = [t for t in names if t != tool and t != PARTNER.get(tool)]
            offered = [tool] + ([NEAR_MISS[tool]] if hard else [])
            offered += rng.sample(pool, n - len(offered))
            rng.shuffle(offered)
            items.append({"battery": "T", "difficulty": "hard" if hard else "standard", "prompt": prompt,
                          "tools_offered": offered, "near_miss_tool": NEAR_MISS[tool] if hard else None,
                          "expected": {"tool": tool, "args": args}})
    for p in NO_TOOL_PROMPTS:  # 24 no-tool items (20%)
        offered = rng.sample(names, rng.randrange(4, 7))
        items.append({"battery": "T", "difficulty": "standard", "prompt": p, "tools_offered": offered,
                      "near_miss_tool": None, "expected": {"tool": None}})
    rng.shuffle(items)
    for i, it in enumerate(items, 1):
        it["item_id"] = f"T{i:03d}"
    return items


# ---------------------------------------------------------------- S: 10 schemas x 10 prompts

FIRST = ["Maria", "Kenji", "Aisha", "Lucas", "Ingrid", "Ravi", "Chloe", "Diego", "Hana", "Samuel", "Fatima", "Noah"]
LAST = ["Lopez", "Tanaka", "Okafor", "Silva", "Nilsen", "Patel", "Martin", "Ruiz", "Kim", "Green", "Haddad", "Weber"]
GENRES = ["fiction", "mystery", "science", "history", "biography", "fantasy"]
CONDITIONS_W = ["sunny", "cloudy", "rain", "snow", "fog"]
DEPTS = ["engineering", "sales", "finance", "marketing", "support"]
COUNTRIES = {"DE": "Germany", "FR": "France", "JP": "Japan", "BR": "Brazil", "CA": "Canada", "KE": "Kenya",
             "IN": "India", "AU": "Australia"}

RECIPES = {  # name -> (vegetarian, plausible ingredients)
    "Lentil Soup": (True, ["lentils", "onion", "carrot", "garlic", "cumin", "vegetable stock"]),
    "Chicken Curry": (False, ["chicken", "onion", "garlic", "ginger", "curry paste", "coconut milk"]),
    "Mushroom Risotto": (True, ["mushrooms", "rice", "onion", "butter", "parmesan", "vegetable stock"]),
    "Beef Tacos": (False, ["beef", "tortillas", "onion", "cheese", "salsa", "lettuce"]),
    "Greek Salad": (True, ["tomato", "cucumber", "feta", "olives", "red onion", "olive oil"]),
    "Pancakes": (True, ["flour", "eggs", "milk", "butter", "sugar", "baking powder"]),
}

SCHEMAS = {
    "contact": obj({"name": {"type": "string"}, "age": {"type": "integer", "minimum": 0},
                    "email": {"type": "string"}, "is_member": {"type": "boolean"}}),
    "product": obj({"sku": {"type": "string", "pattern": r"^[A-Z]{3}-\d{4}$"}, "name": {"type": "string"},
                    "price": {"type": "number", "minimum": 0}, "in_stock": {"type": "boolean"},
                    "tags": {"type": "array", "items": {"type": "string"}, "minItems": 1}}),
    "event": obj({"title": {"type": "string"}, "date": DATE, "attendees": {"type": "integer", "minimum": 0},
                  "location": {"type": "string"}}),
    "book": obj({"title": {"type": "string"}, "author": {"type": "string"},
                 "year": {"type": "integer"}, "genre": {"type": "string", "enum": GENRES}}),
    "address": obj({"street": {"type": "string"}, "city": {"type": "string"}, "postal_code": {"type": "string"},
                    "country_code": {"type": "string", "pattern": r"^[A-Z]{2}$"}}),
    "invoice": obj({"invoice_id": {"type": "string", "pattern": r"^INV-\d{5}$"}, "customer": {"type": "string"},
                    "total": {"type": "number", "minimum": 0}, "currency": {"type": "string", "enum": ["USD", "EUR", "GBP"]},
                    "paid": {"type": "boolean"}}),
    "weather_report": obj({"city": {"type": "string"}, "temp_c": {"type": "number"},
                           "condition": {"type": "string", "enum": CONDITIONS_W},
                           "humidity": {"type": "integer", "minimum": 0, "maximum": 100}}),
    "recipe": obj({"name": {"type": "string"}, "servings": {"type": "integer", "minimum": 1},
                   "prep_minutes": {"type": "integer", "minimum": 0}, "vegetarian": {"type": "boolean"},
                   "ingredients": {"type": "array", "items": {"type": "string"}, "minItems": 1}}),
    "employee": obj({"employee_id": {"type": "string", "pattern": r"^E\d{4}$"},
                     "department": {"type": "string", "enum": DEPTS}, "salary": {"type": "integer", "minimum": 0},
                     "start_date": DATE, "manager": {"type": ["string", "null"]}}),
    "flight": obj({"flight_number": {"type": "string", "pattern": r"^[A-Z]{2}\d{1,4}$"},
                   "origin": {"type": "string", "pattern": r"^[A-Z]{3}$"},
                   "destination": {"type": "string", "pattern": r"^[A-Z]{3}$"},
                   "departure_date": DATE, "seats_available": {"type": "integer", "minimum": 0}}),
}


def num(x) -> str:
    """Print 49.0 as 49 and 24.5 as 24.5 (the expected value stays numeric)."""
    return f"{x:g}"


def person(rng):
    return f"{rng.choice(FIRST)} {rng.choice(LAST)}"


def gen_S(rng: random.Random, sid: str) -> tuple[str, dict]:
    """(facts paragraph, expected object)."""
    if sid == "contact":
        n, age, member = person(rng), rng.randrange(18, 80), rng.random() < 0.5
        email = n.lower().replace(" ", ".") + "@example.com"
        return (f"{n} is {age} years old and can be reached at {email}. {n.split()[0]} "
                f"{'is' if member else 'is not'} a member of the club.",
                {"name": n, "age": age, "email": email, "is_member": member})
    if sid == "product":
        sku = "".join(rng.choice("ABCDEFGHKLMNPRSTW") for _ in range(3)) + f"-{rng.randrange(10**4):04d}"
        name = rng.choice(["Trail Backpack", "Desk Lamp", "Ceramic Mug", "Wireless Mouse", "Yoga Mat", "Water Bottle"])
        price, stock = rng.choice([12.99, 24.5, 49.0, 7.25, 89.99, 15.0]), rng.random() < 0.5
        tags = rng.sample(["outdoor", "office", "kitchen", "gift", "sale", "eco", "new"], 2)
        return (f"The {name} has SKU {sku} and costs {num(price)} dollars. It is {'in stock' if stock else 'out of stock'}. "
                f"Tag it as {tags[0]} and {tags[1]}.",
                {"sku": sku, "name": name, "price": price, "in_stock": stock, "tags": tags})
    if sid == "event":
        t = rng.choice(["Spring Gala", "Hackathon", "Board Meeting", "Charity Run", "Science Fair", "Open House"])
        d, n, loc = rand_date(rng), rng.randrange(10, 500), rng.choice(CITIES)
        return (f"The {t} takes place in {loc} on {MONTHS[d.month - 1]} {d.day}, {d.year}, with {n} attendees expected.",
                {"title": t, "date": d.isoformat(), "attendees": n, "location": loc})
    if sid == "book":
        t = rng.choice(["The Silent River", "Northern Lights", "A Map of Stars", "The Last Orchard",
                        "Echoes of Rome", "Small Machines"])
        a, y, g = person(rng), rng.randrange(1950, 2026), rng.choice(GENRES)
        return f'"{t}" is a {g} book written by {a} and published in {y}.', {"title": t, "author": a, "year": y, "genre": g}
    if sid == "address":
        cc = rng.choice(list(COUNTRIES))
        street = f"{rng.randrange(1, 300)} {rng.choice(['Oak', 'Maple', 'River', 'Station', 'Hill'])} Street"
        city = rng.choice(["Springfield", "Lakeside", "Riverton", "Hillview", "Fairport"])
        pc = f"{rng.randrange(10000, 99999)}"
        return (f"Ship it to {street}, {city}, postal code {pc}, in {COUNTRIES[cc]} (country code {cc}).",
                {"street": street, "city": city, "postal_code": pc, "country_code": cc})
    if sid == "invoice":
        iid, cust = f"INV-{rng.randrange(10**5):05d}", rng.choice(["Acme Corp", "Blue Ocean Ltd", "Northwind", "Globex"])
        total, cur, paid = rng.choice([120.0, 349.99, 1250.5, 78.4, 2000.0]), rng.choice(["USD", "EUR", "GBP"]), rng.random() < 0.5
        return (f"Invoice {iid} was issued to {cust} for a total of {num(total)} {cur}. It has "
                f"{'already been paid' if paid else 'not been paid yet'}.",
                {"invoice_id": iid, "customer": cust, "total": total, "currency": cur, "paid": paid})
    if sid == "weather_report":
        city, t, h = rng.choice(CITIES), rng.choice([-3.5, 0, 12, 18.5, 24, 31]), rng.randrange(20, 100)
        c = rng.choice(["snow", "fog", "cloudy"] if t <= 0 else ["rain", "fog", "cloudy"] if t <= 15 else ["sunny", "cloudy", "rain"])
        return (f"In {city} today the condition is {c}, the temperature is {num(t)} degrees Celsius and humidity is {h} percent.",
                {"city": city, "temp_c": t, "condition": c, "humidity": h})
    if sid == "recipe":
        name = rng.choice(list(RECIPES))
        s, m, (veg, pool) = rng.randrange(2, 9), rng.choice([10, 15, 20, 30, 45]), RECIPES[name]
        ing = rng.sample(pool, 3)
        return (f"{name} serves {s} and takes {m} minutes to prepare. It is {'vegetarian' if veg else 'not vegetarian'}. "
                f"The ingredients are {ing[0]}, {ing[1]} and {ing[2]}.",
                {"name": name, "servings": s, "prep_minutes": m, "vegetarian": veg, "ingredients": ing})
    if sid == "employee":
        eid, dept, sal, d = f"E{rng.randrange(10**4):04d}", rng.choice(DEPTS), rng.choice([52000, 61000, 75000, 98000, 120000]), rand_date(rng)
        mgr = person(rng) if rng.random() < 0.6 else None
        mtxt = f"Their manager is {mgr}." if mgr else "They have no manager, so set manager to null."
        return (f"Employee {eid} joined the {dept} department on {d.isoformat()} with an annual salary of {sal}. {mtxt}",
                {"employee_id": eid, "department": dept, "salary": sal, "start_date": d.isoformat(), "manager": mgr})
    if sid == "flight":
        fn = rng.choice(["BA", "LH", "AF", "UA", "NH", "EK"]) + str(rng.randrange(1, 2000))
        o, dst = rng.sample(AIRPORTS, 2)
        d, seats = rand_date(rng), rng.randrange(0, 40)
        return (f"Flight {fn} departs from {o} to {dst} on {MONTHS[d.month - 1]} {d.day}, {d.year}, "
                f"with {seats} seats still available.",
                {"flight_number": fn, "origin": o, "destination": dst, "departure_date": d.isoformat(), "seats_available": seats})
    raise KeyError(sid)


def s_prompt(facts: str, schema: dict) -> str:
    return (f"{facts}\n\nSchema:\n{json.dumps(schema, indent=2)}\n\n"
            "Return only a JSON object that matches this schema.")


def build_S(rng: random.Random) -> list:
    items = []
    for sid, schema in SCHEMAS.items():
        for _ in range(10):
            facts, expected = gen_S(rng, sid)
            items.append({"battery": "S", "difficulty": "standard", "schema_id": sid, "schema": schema, "facts": facts,
                          "prompt": s_prompt(facts, schema), "expected": expected})
    rng.shuffle(items)
    for i, it in enumerate(items, 1):
        it["item_id"] = f"S{i:03d}"
    return items


# ---------------------------------------------------------------- I: 10 constraint types

TASKS = [
    "Write a short blog post about learning to cook.", "Write a note to a neighbor about a lost cat.",
    "Describe your ideal weekend.", "Write a short story about a lighthouse keeper.",
    "Explain why sleep matters to a teenager.", "Write a product description for a reusable water bottle.",
    "Write a short speech for a friend's birthday.", "Describe a walk through a city park in autumn.",
    "Write advice for someone starting their first job.", "Explain how to plant a small herb garden.",
    "Write a short review of a fictional coffee shop.", "Describe the benefits of reading every day.",
    "Write a letter to your future self.", "Explain how a library works to a child.",
    "Write a short motivational message for runners.", "Describe a memorable train journey.",
    "Write a welcome message for new members of a chess club.", "Explain why recycling is useful.",
    "Write a short post about adopting a dog.", "Describe a perfect breakfast.",
    "Write tips for staying focused while studying.", "Describe what makes a good teacher.",
    "Write a short guide to visiting a museum.", "Explain the joy of learning a musical instrument.",
]
KEYWORDS = ["community", "balance", "future", "simple", "energy", "history", "journey", "practice", "patience", "curious"]
EXCLUDE = ["very", "really", "important", "amazing", "great", "also"]
END_PHRASES = ["Is there anything else I can help with?", "Let me know if you have additional questions.",
               "That is all for now.", "Thank you for reading."]
START_WORDS = ["Today", "Imagine", "Honestly", "Remember", "Sometimes"]
TYPES = ["word_count", "include_keywords", "exclude_word", "bullet_count", "lowercase", "ends_with", "no_commas",
         "paragraphs", "starts_with", "title"]
CONFLICTS = {frozenset(p) for p in [("bullet_count", "paragraphs"), ("starts_with", "title"),
                                    ("starts_with", "bullet_count")]}


def constraint(rng: random.Random, t: str, chosen: set) -> dict:
    if t == "word_count":
        lo = rng.choice([40, 60, 80, 100])
        if "paragraphs" in chosen or "bullet_count" in chosen:
            lo = max(lo, 60)
        return {"type": t, "min": lo, "max": lo + rng.choice([40, 60, 80])}
    if t == "include_keywords":
        return {"type": t, "keywords": rng.sample(KEYWORDS, 2)}
    if t == "exclude_word":
        return {"type": t, "word": rng.choice(EXCLUDE)}
    if t == "bullet_count":
        return {"type": t, "n": rng.choice([3, 4, 5])}
    if t == "ends_with":
        return {"type": t, "phrase": rng.choice(END_PHRASES)}
    if t == "paragraphs":
        return {"type": t, "n": rng.choice([2, 3, 4])}
    if t == "starts_with":
        return {"type": t, "word": rng.choice(START_WORDS)}
    return {"type": t}  # lowercase, no_commas, title


def instruction(c: dict) -> str:
    t = c["type"]
    if t == "word_count":
        return f"Your response must be between {c['min']} and {c['max']} words long."
    if t == "include_keywords":
        return f'Include the words "{c["keywords"][0]}" and "{c["keywords"][1]}" in your response.'
    if t == "exclude_word":
        return f'Do not use the word "{c["word"]}" anywhere in your response.'
    if t == "bullet_count":
        return (f"Your answer must contain exactly {c['n']} bullet points. Use markdown bullet points such as:\n"
                "- This is a point.")
    if t == "lowercase":
        return "Your entire response must be in lowercase letters. No capital letters are allowed."
    if t == "ends_with":
        return f'Finish your response with this exact phrase, with no other words after it: "{c["phrase"]}"'
    if t == "no_commas":
        return "Do not use any commas in your response."
    if t == "paragraphs":
        return (f"There should be exactly {c['n']} paragraphs. Separate the paragraphs with the markdown "
                "divider: ***")
    if t == "starts_with":
        return f'The very first word of your response must be "{c["word"]}".'
    if t == "title":
        return "Give your response a title wrapped in double angular brackets, such as <<my title>>."
    raise KeyError(t)


def build_I(rng: random.Random) -> list:
    items = []
    # 40 items each with 1, 2 and 3 constraints; 1-constraint items cycle through all 10 types (4 each).
    sizes = [1] * 40 + [2] * 40 + [3] * 40
    for idx, size in enumerate(sizes):
        chosen: list[str] = []
        if size == 1:
            chosen = [TYPES[idx % len(TYPES)]]
        else:
            while len(chosen) < size:
                t = rng.choice(TYPES)
                if t in chosen or any(frozenset((t, u)) in CONFLICTS for u in chosen):
                    continue
                chosen.append(t)
        cons = []
        for t in chosen:
            c = constraint(rng, t, set(chosen))
            if t == "exclude_word":  # never forbid a word that is also required
                kw = next((x["keywords"] for x in cons if x["type"] == "include_keywords"), [])
                while c["word"] in kw:
                    c = constraint(rng, t, set(chosen))
            if "lowercase" in chosen and t in ("starts_with", "ends_with"):  # keep the instructions consistent
                key = "word" if t == "starts_with" else "phrase"
                c[key] = c[key].lower()
            cons.append(c)
        if any(c["type"] == "include_keywords" for c in cons):  # and the converse
            ex = next((c["word"] for c in cons if c["type"] == "exclude_word"), None)
            assert ex not in next(c["keywords"] for c in cons if c["type"] == "include_keywords")
        task = TASKS[idx % len(TASKS)]
        prompt = task + "\n\n" + "\n".join(instruction(c) for c in cons)
        items.append({"battery": "I", "difficulty": "hard" if size == 3 else "standard", "task": task,
                      "constraints": cons, "prompt": prompt})
    rng.shuffle(items)
    for i, it in enumerate(items, 1):
        it["item_id"] = f"I{i:03d}"
    return items


# ---------------------------------------------------------------- entry

def build() -> dict:
    rng = random.Random(SEED)
    T, S, I = build_T(rng), build_S(rng), build_I(rng)
    return {"version": "fidelity_items_v1", "seed": SEED, "tool_library": LIBRARY, "core_tools": list(TOOLS),
            "near_miss_tools": list(NEAR_MISS_TOOLS),
            "counts": {"T": len(T), "S": len(S), "I": len(I)}, "T": T, "S": S, "I": I}


def main():
    data = build()
    assert data["counts"] == {"T": 120, "S": 100, "I": 120}, data["counts"]
    assert sum(it["expected"]["tool"] is None for it in data["T"]) == 24
    assert sum(it["difficulty"] == "hard" for it in data["T"]) == 30
    assert sum(it["difficulty"] == "hard" for it in data["I"]) == 40
    text = json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.name}: {data['counts']}, sha256 {hashlib.sha256(text.encode('utf-8')).hexdigest()}")


if __name__ == "__main__":
    main()
