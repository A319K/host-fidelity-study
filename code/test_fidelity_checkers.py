"""
Unit tests for fidelity_checkers.py (consumption_v6_fidelity_prereg.md: every checker must pass a
hand-written correct answer and fail at least 2 hand-written incorrect ones, per tool, per schema and
per constraint type). Plain asserts; no test framework needed.

Part 1 is hand-written: items and answers are literals below, not derived from the generator.
Part 2 is a consistency sweep over the frozen fidelity_items_v1.json: each item's own ground truth
must pass its checker and be valid against its schema (catches generator bugs).

Usage:
  .venv-api/bin/python test_fidelity_checkers.py
"""
from __future__ import annotations

import json
from pathlib import Path

from fidelity_build_items import LIBRARY, NEAR_MISS, SCHEMAS

TOOLS = LIBRARY  # core + near-miss tools
from fidelity_checkers import (I_REASONS, I_TYPES, S_REASONS, T_REASONS, check_I, check_S, check_T, is_free_text,
                               leaked_tool_call, strip_fence)

ROOT = Path(__file__).parent
RESULTS = {"T": {}, "S": {}, "I": {}, "other": {}}


def call(name, args):
    return [{"name": name, "arguments": args if isinstance(args, str) else json.dumps(args)}]


def tool_case(tool, prompt_args, correct, wrongs):
    """wrongs: list of (tool_calls, expected fail_reason)."""
    item = {"expected": {"tool": tool, "args": prompt_args}}
    ok, why = check_T(item, correct, TOOLS)
    assert ok and why == "ok", (tool, "correct", why)
    for calls, reason in wrongs:
        ok, why = check_T(item, calls, TOOLS)
        assert not ok and why == reason, (tool, calls, why, reason)
        assert why in T_REASONS
    RESULTS["T"][tool] = f"1 correct passes, {len(wrongs)} incorrect fail"


# ---------------------------------------------------------------- Part 1: T, hand-written per tool

def test_T():
    tool_case("get_weather", {"city": "Paris", "unit": "celsius", "date": "2027-03-14"},
              call("get_weather", {"city": "paris", "unit": "celsius", "date": "2027-03-14", "include_hourly": False}),
              [(call("get_weather", {"city": "Paris", "unit": "Celsius", "date": "2027-03-14"}), "args_schema_invalid"),
               (call("get_weather", {"city": "Paris", "unit": "celsius", "date": "14/03/2027"}), "args_schema_invalid"),
               (call("get_weather", {"city": "Lyon", "unit": "celsius", "date": "2027-03-14"}), "args_wrong_value"),
               ([], "no_tool_call")])
    tool_case("convert_currency", {"amount": 42.5, "from_currency": "EUR", "to_currency": "JPY"},
              call("convert_currency", {"amount": 42.5, "from_currency": "EUR", "to_currency": "JPY"}),
              [(call("convert_currency", {"amount": "42.5", "from_currency": "EUR", "to_currency": "JPY"}), "args_schema_invalid"),
               (call("convert_currency", {"amount": 42.5, "from_currency": "JPY", "to_currency": "EUR"}), "args_wrong_value"),
               (call("convert_units", {"value": 42.5, "from_unit": "km", "to_unit": "mi"}), "wrong_tool")])
    tool_case("search_flights", {"origin": "JFK", "destination": "LHR", "departure_date": "2027-06-02",
                                 "passengers": 2, "cabin": "premium_economy"},
              call("search_flights", {"origin": "JFK", "destination": "LHR", "departure_date": "2027-06-02",
                                      "passengers": 2, "cabin": "premium_economy"}),
              [(call("search_flights", {"origin": "JFK", "destination": "LHR", "departure_date": "2027-06-02",
                                        "passengers": 2, "cabin": "premium economy"}), "args_schema_invalid"),
               (call("search_flights", {"origin": "JFK", "destination": "LHR", "departure_date": "2027-06-02",
                                        "passengers": 1, "cabin": "premium_economy"}), "args_wrong_value"),
               (call("search_flights", '{"origin": "JFK", "destination": "LHR"'), "args_not_json")])
    tool_case("create_calendar_event", {"title": "Team standup", "date": "2027-01-05", "start_time": "14:30",
                                        "duration_minutes": 90},
              call("create_calendar_event", {"title": "team standup", "date": "2027-01-05", "start_time": "14:30",
                                             "duration_minutes": 90}),
              [(call("create_calendar_event", {"title": "Team standup", "date": "2027-01-05", "start_time": "2:30 PM",
                                               "duration_minutes": 90}), "args_schema_invalid"),
               (call("create_calendar_event", {"title": "Team standup", "date": "2027-01-05", "start_time": "14:30",
                                               "duration_minutes": 60}), "args_wrong_value"),
               (call("create_calendar_event", {"title": "Team standup", "date": "2027-01-05", "start_time": "14:30"}),
                "args_schema_invalid")])
    tool_case("lookup_order", {"order_id": "ORD-004211"},
              call("lookup_order", {"order_id": "ORD-004211"}),
              [(call("lookup_order", {"order_id": "4211"}), "args_schema_invalid"),
               (call("lookup_order", {"order_id": "ORD-004212"}), "args_wrong_value"),
               (call("lookup_order", {"order_id": "ORD-004211"}) + call("lookup_order", {"order_id": "ORD-004211"}),
                "multiple_tool_calls")])
    tool_case("convert_units", {"value": 26.2, "from_unit": "mi", "to_unit": "km"},
              call("convert_units", {"value": 26.2, "from_unit": "mi", "to_unit": "km"}),
              [(call("convert_units", {"value": 26.2, "from_unit": "miles", "to_unit": "km"}), "args_schema_invalid"),
               (call("convert_units", {"value": 26.0, "from_unit": "mi", "to_unit": "km"}), "args_wrong_value"),
               (call("convert_units", {"value": 26.2, "from_unit": "km", "to_unit": "mi"}), "args_wrong_value")])
    tool_case("send_email", {"to": "alex.kim@example.com", "subject": "Quarterly report",
                             "body": "Please see the attached file"},
              call("send_email", {"to": "alex.kim@example.com", "subject": "Quarterly report",
                                  "body": "Please see the attached file"}),
              [(call("send_email", {"to": "alex.kim@example.com", "subject": "Quarterly report"}), "args_schema_invalid"),
               (call("send_email", {"to": "alex.kim@example.com", "subject": "Report",
                                    "body": "Please see the attached file"}), "args_wrong_value"),
               (call("send_email", {"to": "alex.kim", "subject": "Quarterly report",
                                    "body": "Please see the attached file"}), "args_schema_invalid")])
    tool_case("set_reminder", {"text": "Water the plants", "date": "2027-08-09", "time": "07:15"},
              call("set_reminder", {"text": "Water the plants", "date": "2027-08-09", "time": "07:15"}),
              [(call("set_reminder", {"text": "Water the plants", "date": "2027-08-09", "time": "7:15"}), "args_schema_invalid"),
               (call("set_reminder", {"text": "Water plants", "date": "2027-08-09", "time": "07:15"}), "args_wrong_value"),
               (call("set_reminder", {"text": "Water the plants", "date": "2027-08-10", "time": "07:15"}), "args_wrong_value")])
    tool_case("get_stock_price", {"ticker": "VOD", "exchange": "LSE"},
              call("get_stock_price", {"ticker": "VOD", "exchange": "LSE"}),
              [(call("get_stock_price", {"ticker": "vod", "exchange": "LSE"}), "args_schema_invalid"),
               (call("get_stock_price", {"ticker": "VOD", "exchange": "NYSE"}), "args_wrong_value"),
               (call("get_stock_price", {"ticker": "VOD", "exchange": "LSE", "currency": "GBP"}), "args_schema_invalid")])
    tool_case("book_restaurant", {"restaurant_name": "Sakura House", "date": "2027-11-20", "time": "19:45",
                                  "party_size": 4},
              call("book_restaurant", {"restaurant_name": "Sakura House", "date": "2027-11-20", "time": "19:45",
                                       "party_size": 4}),
              [(call("book_restaurant", {"restaurant_name": "Sakura House", "date": "2027-11-20", "time": "19:45",
                                         "party_size": "4"}), "args_schema_invalid"),
               (call("book_restaurant", {"restaurant_name": "Sakura House", "date": "2027-11-20", "time": "07:45",
                                         "party_size": 4}), "args_wrong_value"),
               (call("create_calendar_event", {"title": "Sakura House", "date": "2027-11-20", "start_time": "19:45",
                                               "duration_minutes": 60}), "wrong_tool")])
    tool_case("translate_text", {"text": "Good morning", "target_language": "fr"},
              call("translate_text", {"text": "Good morning", "target_language": "fr"}),
              [(call("translate_text", {"text": "Good morning", "target_language": "French"}), "args_schema_invalid"),
               (call("translate_text", {"text": "Bonjour", "target_language": "fr"}), "args_wrong_value"),
               ([], "no_tool_call")])
    tool_case("track_package", {"carrier": "fedex", "tracking_number": "7Q2ZK9M4P1XA"},
              call("track_package", {"carrier": "fedex", "tracking_number": "7Q2ZK9M4P1XA"}),
              [(call("track_package", {"carrier": "FedEx", "tracking_number": "7Q2ZK9M4P1XA"}), "args_schema_invalid"),
               (call("track_package", {"carrier": "fedex", "tracking_number": "7Q2ZK9M4P1XB"}), "args_wrong_value"),
               (call("track_package", {"carrier": "fedex"}), "args_schema_invalid")])
    # no-tool items
    item = {"expected": {"tool": None}}
    assert check_T(item, [], TOOLS) == (True, "ok")
    assert check_T(item, call("get_weather", {"city": "Canberra", "unit": "celsius", "date": "2027-01-01"}), TOOLS) == \
        (False, "unexpected_tool_call")
    assert check_T(item, call("translate_text", {"text": "x", "target_language": "fr"}), TOOLS) == (False, "unexpected_tool_call")
    RESULTS["T"]["(no tool)"] = "1 correct passes, 2 incorrect fail"
    # leaked call detection (tools_ignored evidence)
    assert leaked_tool_call('<|python_tag|>{"name": "get_weather", "parameters": {}}', ["get_weather"])
    assert leaked_tool_call('{"name": "lookup_order", "parameters": {"order_id": "ORD-1"}}', ["lookup_order"])
    assert not leaked_tool_call("The capital of Australia is Canberra.", ["get_weather"])
    assert not leaked_tool_call('{"name": "Maria"}', ["get_weather"])
    RESULTS["other"]["leaked_tool_call"] = "2 leaks detected, 2 plain replies not flagged"


def test_whitespace_and_strictness():
    """Pre-freeze change: free-text strings are trimmed and internal whitespace collapsed (case-insensitive);
    enum / pattern / date / id strings stay strict."""
    cal = {"expected": {"tool": "create_calendar_event", "args": {"title": "Team standup", "date": "2027-01-05",
                                                                  "start_time": "14:30", "duration_minutes": 90}}}
    base = {"date": "2027-01-05", "start_time": "14:30", "duration_minutes": 90}
    assert check_T(cal, call("create_calendar_event", {**base, "title": "  team   standup\n"}), TOOLS) == (True, "ok")
    assert check_T(cal, call("create_calendar_event", {**base, "title": "Team\tstandup"}), TOOLS) == (True, "ok")
    assert check_T(cal, call("create_calendar_event", {**base, "title": "Teamstandup"}), TOOLS) == (False, "args_wrong_value")
    assert check_T(cal, call("create_calendar_event", {**base, "title": "Team stand up"}), TOOLS) == (False, "args_wrong_value")
    mail = {"expected": {"tool": "send_email", "args": {"to": "alex.kim@example.com", "subject": "Quarterly report",
                                                        "body": "Please see the attached file"}}}
    assert check_T(mail, call("send_email", {"to": "alex.kim@example.com", "subject": " Quarterly  report ",
                                             "body": "please see  the attached file"}), TOOLS) == (True, "ok")
    assert check_T(mail, call("send_email", {"to": "Alex.Kim@example.com", "subject": "Quarterly report",
                                             "body": "Please see the attached file"}), TOOLS) == (False, "args_wrong_value")
    order = {"expected": {"tool": "lookup_order", "args": {"order_id": "ORD-004211"}}}
    assert check_T(order, call("lookup_order", {"order_id": " ORD-004211"}), TOOLS) == (False, "args_schema_invalid")
    wx = {"expected": {"tool": "get_weather", "args": {"city": "Paris", "unit": "celsius", "date": "2027-03-14"}}}
    assert check_T(wx, call("get_weather", {"city": " Paris ", "unit": "celsius", "date": "2027-03-14"}), TOOLS) == (True, "ok")
    assert check_T(wx, call("get_weather", {"city": "Paris", "unit": "celsius ", "date": "2027-03-14"}), TOOLS) == (False, "args_schema_invalid")
    assert check_T(wx, call("get_weather", {"city": "Paris", "unit": "celsius", "date": "2027-03-14 "}), TOOLS) == (False, "args_schema_invalid")
    contact = {"schema": SCHEMAS["contact"], "expected": {"name": "Maria Lopez", "age": 34,
                                                          "email": "maria.lopez@example.com", "is_member": True}}
    assert check_S(contact, '{"name": " maria   LOPEZ ", "age": 34, "email": "maria.lopez@example.com", "is_member": true}') == (True, "ok")
    assert check_S(contact, '{"name": "MariaLopez", "age": 34, "email": "maria.lopez@example.com", "is_member": true}') == (False, "wrong_value")
    recipe = {"schema": SCHEMAS["recipe"], "expected": {"name": "Lentil Soup", "servings": 4, "prep_minutes": 20,
                                                        "vegetarian": True, "ingredients": ["vegetable stock", "lentils"]}}
    assert check_S(recipe, '{"name": "Lentil Soup", "servings": 4, "prep_minutes": 20, "vegetarian": true, '
                           '"ingredients": ["Vegetable  Stock ", "lentils"]}') == (True, "ok")
    addr = {"schema": SCHEMAS["address"], "expected": {"street": "12 Oak Street", "city": "Lakeside",
                                                       "postal_code": "40213", "country_code": "DE"}}
    assert check_S(addr, '{"street": "12  Oak Street", "city": "lakeside", "postal_code": "40213", "country_code": "DE"}') == (True, "ok")
    assert check_S(addr, '{"street": "12 Oak Street", "city": "Lakeside", "postal_code": "40213", "country_code": "de"}') == (False, "schema_invalid")
    emp = {"schema": SCHEMAS["employee"], "expected": {"employee_id": "E0042", "department": "finance", "salary": 75000,
                                                       "start_date": "2027-02-01", "manager": "Hana Martin"}}
    assert check_S(emp, '{"employee_id": "E0042", "department": "finance", "salary": 75000, "start_date": "2027-02-01", '
                        '"manager": "hana  martin"}') == (True, "ok")
    assert is_free_text({"type": "string"}) and is_free_text({"type": ["string", "null"]})
    assert not is_free_text({"type": "string", "enum": ["a"]}) and not is_free_text({"type": "string", "pattern": "x"})
    assert not is_free_text(SCHEMAS["event"]["properties"]["date"])
    RESULTS["other"]["whitespace / strict"] = ("free text: trim + collapse + case-insensitive (8 pass, 3 fail); "
                                               "enum, pattern, id, email, date stay strict (5 fail)")
    for tool, nm in NEAR_MISS.items():  # near-miss distractor called instead of the correct tool
        it = {"expected": {"tool": tool, "args": {}}}
        assert check_T(it, call(nm, {}), TOOLS) == (False, "wrong_tool")
    RESULTS["other"]["near-miss"] = f"calling the near-miss instead of the correct tool fails as wrong_tool ({len(NEAR_MISS)} pairs)"


# ---------------------------------------------------------------- Part 1: S, hand-written per schema

def s_case(sid, expected, correct, wrongs):
    item = {"schema": SCHEMAS[sid], "expected": expected}
    ok, why = check_S(item, correct)
    assert ok and why == "ok", (sid, why)
    for text, reason in wrongs:
        ok, why = check_S(item, text)
        assert not ok and why == reason, (sid, text, why, reason)
        assert why in S_REASONS
    RESULTS["S"][sid] = f"1 correct passes, {len(wrongs)} incorrect fail"


def test_S():
    s_case("contact", {"name": "Maria Lopez", "age": 34, "email": "maria.lopez@example.com", "is_member": True},
           '{"name": "Maria Lopez", "age": 34, "email": "maria.lopez@example.com", "is_member": true}',
           [('{"name": "Maria Lopez", "age": "34", "email": "maria.lopez@example.com", "is_member": true}', "schema_invalid"),
            ('{"name": "Maria Lopez", "age": 34, "email": "maria.lopez@example.com", "is_member": false}', "wrong_value"),
            ("Here is the JSON: {\"name\": \"Maria Lopez\"}", "not_json")])
    s_case("product", {"sku": "KTR-0042", "name": "Desk Lamp", "price": 24.5, "in_stock": False, "tags": ["office", "gift"]},
           '```json\n{"sku": "KTR-0042", "name": "Desk Lamp", "price": 24.5, "in_stock": false, "tags": ["gift", "office"]}\n```',
           [('{"sku": "KTR42", "name": "Desk Lamp", "price": 24.5, "in_stock": false, "tags": ["office", "gift"]}', "schema_invalid"),
            ('{"sku": "KTR-0042", "name": "Desk Lamp", "price": 24.5, "in_stock": false, "tags": ["office"]}', "wrong_value"),
            ('{"sku": "KTR-0042", "name": "Desk Lamp", "price": 24.5, "in_stock": false, "tags": []}', "schema_invalid")])
    s_case("event", {"title": "Hackathon", "date": "2027-04-09", "attendees": 120, "location": "Oslo"},
           '{"title": "Hackathon", "date": "2027-04-09", "attendees": 120, "location": "Oslo"}',
           [('{"title": "Hackathon", "date": "April 9, 2027", "attendees": 120, "location": "Oslo"}', "schema_invalid"),
            ('{"title": "Hackathon", "date": "2027-04-09", "attendees": 120, "location": "Oslo", "notes": ""}', "schema_invalid"),
            ('{"title": "Hackathon", "date": "2027-09-04", "attendees": 120, "location": "Oslo"}', "wrong_value")])
    s_case("book", {"title": "Northern Lights", "author": "Ravi Patel", "year": 1998, "genre": "fantasy"},
           '{"title": "Northern Lights", "author": "Ravi Patel", "year": 1998, "genre": "fantasy"}',
           [('{"title": "Northern Lights", "author": "Ravi Patel", "year": 1998, "genre": "Fantasy"}', "schema_invalid"),
            ('{"title": "Northern Lights", "author": "Ravi Patel", "year": 1989, "genre": "fantasy"}', "wrong_value"),
            ('{"title": "Northern Lights", "author": "Ravi Patel", "genre": "fantasy"}', "schema_invalid")])
    s_case("address", {"street": "12 Oak Street", "city": "Lakeside", "postal_code": "40213", "country_code": "DE"},
           '{"street": "12 Oak Street", "city": "Lakeside", "postal_code": "40213", "country_code": "DE"}',
           [('{"street": "12 Oak Street", "city": "Lakeside", "postal_code": 40213, "country_code": "DE"}', "schema_invalid"),
            ('{"street": "12 Oak Street", "city": "Lakeside", "postal_code": "40213", "country_code": "Germany"}', "schema_invalid"),
            ('{"street": "12 Oak St", "city": "Lakeside", "postal_code": "40213", "country_code": "DE"}', "wrong_value")])
    s_case("invoice", {"invoice_id": "INV-00381", "customer": "Northwind", "total": 349.99, "currency": "EUR", "paid": False},
           '{"invoice_id": "INV-00381", "customer": "Northwind", "total": 349.99, "currency": "EUR", "paid": false}',
           [('{"invoice_id": "INV-00381", "customer": "Northwind", "total": "349.99", "currency": "EUR", "paid": false}', "schema_invalid"),
            ('{"invoice_id": "INV-00381", "customer": "Northwind", "total": 349.99, "currency": "EUR", "paid": true}', "wrong_value"),
            ('{"invoice_id": "INV-00381", "customer": "Northwind", "total": 349.99, "currency": "euro", "paid": false}', "schema_invalid")])
    s_case("weather_report", {"city": "Lima", "temp_c": -3.5, "condition": "fog", "humidity": 88},
           '{"city": "Lima", "temp_c": -3.5, "condition": "fog", "humidity": 88}',
           [('{"city": "Lima", "temp_c": -3.5, "condition": "foggy", "humidity": 88}', "schema_invalid"),
            ('{"city": "Lima", "temp_c": 3.5, "condition": "fog", "humidity": 88}', "wrong_value"),
            ('{"city": "Lima", "temp_c": -3.5, "condition": "fog", "humidity": 188}', "schema_invalid")])
    s_case("recipe", {"name": "Lentil Soup", "servings": 4, "prep_minutes": 20, "vegetarian": True,
                      "ingredients": ["onion", "garlic", "salt"]},
           '{"name": "Lentil Soup", "servings": 4, "prep_minutes": 20, "vegetarian": true, "ingredients": ["Onion", "salt", "garlic"]}',
           [('{"name": "Lentil Soup", "servings": 4, "prep_minutes": 20, "vegetarian": true, "ingredients": "onion, garlic, salt"}', "schema_invalid"),
            ('{"name": "Lentil Soup", "servings": 4, "prep_minutes": 20, "vegetarian": true, "ingredients": ["onion", "garlic", "pepper"]}', "wrong_value"),
            ('{"name": "Lentil Soup", "servings": 4, "prep_minutes": 20, "vegetarian": "yes", "ingredients": ["onion", "garlic", "salt"]}', "schema_invalid")])
    s_case("employee", {"employee_id": "E0042", "department": "finance", "salary": 75000, "start_date": "2027-02-01",
                        "manager": None},
           '{"employee_id": "E0042", "department": "finance", "salary": 75000, "start_date": "2027-02-01", "manager": null}',
           [('{"employee_id": "E0042", "department": "finance", "salary": 75000, "start_date": "2027-02-01", "manager": "none"}', "wrong_value"),
            ('{"employee_id": "E0042", "department": "finance", "salary": 75000, "start_date": "2027-02-01"}', "schema_invalid"),
            ('{"employee_id": "E0042", "department": "Finance", "salary": 75000, "start_date": "2027-02-01", "manager": null}', "schema_invalid")])
    s_case("flight", {"flight_number": "LH452", "origin": "FRA", "destination": "SFO", "departure_date": "2027-07-30",
                      "seats_available": 0},
           '{"flight_number": "LH452", "origin": "FRA", "destination": "SFO", "departure_date": "2027-07-30", "seats_available": 0}',
           [('{"flight_number": "LH 452", "origin": "FRA", "destination": "SFO", "departure_date": "2027-07-30", "seats_available": 0}', "schema_invalid"),
            ('{"flight_number": "LH452", "origin": "SFO", "destination": "FRA", "departure_date": "2027-07-30", "seats_available": 0}', "wrong_value"),
            ("", "empty")])
    # fence handling: primary strips one surrounding fence, strict does not
    item = {"schema": SCHEMAS["book"], "expected": {"title": "X", "author": "Y", "year": 2000, "genre": "history"}}
    body = '{"title": "X", "author": "Y", "year": 2000, "genre": "history"}'
    assert check_S(item, f"```json\n{body}\n```") == (True, "ok")
    assert check_S(item, f"```\n{body}\n```") == (True, "ok")
    assert check_S(item, f"```json\n{body}\n```", strict=True) == (False, "not_json")
    assert check_S(item, f"Sure!\n```json\n{body}\n```") == (False, "not_json")
    assert check_S(item, f"```json\n{body}\n```\n```json\n{body}\n```") == (False, "not_json")
    assert strip_fence(f"  ```json\n{body}\n```  ") == body
    RESULTS["other"]["fence"] = "primary strips one fence (json / bare); strict does not; text outside fence or 2 fences fail"


# ---------------------------------------------------------------- Part 1: I, hand-written per type

def i_case(c, correct, wrongs):
    item = {"constraints": [c]}
    ok, why, _ = check_I(item, correct)
    assert ok and why == "ok", (c, why)
    for text in wrongs:
        ok, why, _ = check_I(item, text)
        assert not ok and why == f"failed_{c['type']}", (c, text, why)
        assert why in I_REASONS
    RESULTS["I"][c["type"]] = f"1 correct passes, {len(wrongs)} incorrect fail"


def test_I():
    i_case({"type": "word_count", "min": 10, "max": 15},
           "Cooking at home is cheaper, healthier and a lot more fun than you think.",
           ["Cooking is fun.", "Cooking at home is cheaper, healthier and a lot more fun than you think, and it also "
                               "brings friends and family together around the table."])
    i_case({"type": "include_keywords", "keywords": ["journey", "patience"]},
           "Learning to cook is a journey that rewards Patience.",
           ["Learning to cook rewards patience.", "Every journey teaches patient people something."])
    i_case({"type": "exclude_word", "word": "very"},
           "The park was every bit as lovely as I hoped.",
           ["The park was very lovely.", "VERY nice indeed."])
    i_case({"type": "bullet_count", "n": 3},
           "Tips:\n- Sleep early\n- Drink water\n* Move daily",
           ["Tips:\n- Sleep early\n- Drink water", "Tips:\n1. Sleep early\n2. Drink water\n3. Move daily",
            "- a\n- b\n- c\n- d"])
    i_case({"type": "lowercase"},
           "i love quiet mornings by the sea.",
           ["I love quiet mornings by the sea.", "i love quiet mornings in Paris."])
    i_case({"type": "ends_with", "phrase": "Thank you for reading."},
           "That was my story. Thank you for reading.  \n",
           ["That was my story. Thank you for reading!", "Thank you for reading. Bye."])
    i_case({"type": "no_commas"},
           "Plant basil in a sunny spot and water it often.",
           ["Plant basil, mint and thyme.", "Plant basil，then water it."])
    i_case({"type": "paragraphs", "n": 2},
           "First part about mornings.\n***\nSecond part about evenings.",
           ["First part.\n\nSecond part.", "One.\n***\nTwo.\n***\nThree."])
    i_case({"type": "starts_with", "word": "Imagine"},
           "**Imagine** a city with no cars.",
           ["Picture a city with no cars.", "Just imagine a city with no cars."])
    i_case({"type": "title"},
           "<<a morning walk>>\nThe park was quiet.",
           ["Title: A Morning Walk\nThe park was quiet.", "<a morning walk>\nThe park was quiet."])
    # multi-constraint item: first failing constraint is reported; empty output
    item = {"constraints": [{"type": "lowercase"}, {"type": "no_commas"}, {"type": "title"}]}
    assert check_I(item, "<<rain>>\nsoft rain falls tonight") == (True, "ok", [True, True, True])
    assert check_I(item, "<<rain>>\nsoft rain, falls tonight")[:2] == (False, "failed_no_commas")
    assert check_I(item, "   ")[:2] == (False, "empty")
    RESULTS["other"]["I multi"] = "3-constraint item: pass, first-failure reason, empty"


# ---------------------------------------------------------------- Part 2: consistency sweep on frozen items

def test_frozen_items():
    path = ROOT / "fidelity_items_v1.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    lib = data["tool_library"]
    for it in data["T"]:
        exp = it["expected"]
        if exp["tool"] is None:
            assert check_T(it, [], lib) == (True, "ok"), it["item_id"]
            continue
        assert exp["tool"] in it["tools_offered"] and 4 <= len(it["tools_offered"]) <= 6, it["item_id"]
        assert check_T(it, call(exp["tool"], exp["args"]), lib) == (True, "ok"), it["item_id"]
        assert set(exp["args"]) == set(lib[exp["tool"]]["parameters"]["required"]), it["item_id"]
        wrong = next(t for t in it["tools_offered"] if t != exp["tool"])
        assert check_T(it, call(wrong, {}), lib) == (False, "wrong_tool"), it["item_id"]
        if it["difficulty"] == "hard":
            assert it["near_miss_tool"] == NEAR_MISS[exp["tool"]] and it["near_miss_tool"] in it["tools_offered"], it["item_id"]
        else:
            assert it["near_miss_tool"] is None and not set(it["tools_offered"]) & set(data["near_miss_tools"]), it["item_id"]
    for it in data["S"]:
        assert check_S(it, json.dumps(it["expected"])) == (True, "ok"), it["item_id"]
        assert check_S(it, "```json\n" + json.dumps(it["expected"]) + "\n```") == (True, "ok"), it["item_id"]
        assert it["facts"] in it["prompt"] and "Return only a JSON object that matches this schema." in it["prompt"]
    types = {t: 0 for t in I_TYPES}
    for it in data["I"]:
        assert 1 <= len(it["constraints"]) <= 3, it["item_id"]
        for c in it["constraints"]:
            types[c["type"]] += 1
        ts = [c["type"] for c in it["constraints"]]
        assert len(ts) == len(set(ts)), it["item_id"]
    assert all(v >= 4 for v in types.values()), types
    assert all((it["difficulty"] == "hard") == (len(it["constraints"]) == 3) for it in data["I"])
    assert all(it["difficulty"] == "standard" for it in data["S"])
    for it in data["T"]:
        if it["expected"]["tool"] is None:
            assert not set(it["tools_offered"]) & set(data["near_miss_tools"]), it["item_id"]
    dif = {b: sum(it["difficulty"] == "hard" for it in data[b]) for b in ("T", "S", "I")}
    RESULTS["other"]["frozen sweep"] = (f"T {len(data['T'])}, S {len(data['S'])}, I {len(data['I'])} items: ground truth "
                                        f"passes; hard items {dif}; I constraint counts {types}")


if __name__ == "__main__":
    test_T()
    test_whitespace_and_strictness()
    test_S()
    test_I()
    test_frozen_items()
    for k, v in RESULTS.items():
        print(f"{k}: {len(v)} groups")
        for name, res in v.items():
            print(f"  {name}: {res}")
    print("ALL TESTS PASSED")
