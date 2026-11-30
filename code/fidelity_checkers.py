"""
Tier 6 fidelity table -- deterministic checkers (consumption_v6_fidelity_prereg.md). No LLM judges.

check_T(item, tool_calls, library)      tool calling
check_S(item, content, strict=False)    structured output (primary: one surrounding fence removed)
check_I(item, content)                  instruction following

Each returns (passed: bool, fail_reason: str), fail_reason drawn from a fixed enum per battery
("ok" on pass). check_I also returns the per-constraint results.

`tool_calls` is a list of {"name": str, "arguments": str} taken from the response's
message.tool_calls (the runner normalises the OpenAI format to this).

Normalisation for expected values (prereg + pre-freeze change, A1): free-text strings (no enum, pattern
or format in the field's schema: titles, bodies, names, cities) are trimmed, internal whitespace runs are
collapsed, and compared case-insensitively; enum, pattern and date strings (codes, ids, dates) compare
exactly (dates by ISO date equality); numbers within 1e-6 (booleans are not numbers); arrays as multisets
of normalised elements; null equals only null.

Unit tests: test_fidelity_checkers.py.
"""
from __future__ import annotations

import json
import re
from datetime import date

from jsonschema import Draft202012Validator

T_REASONS = ("ok", "no_tool_call", "multiple_tool_calls", "wrong_tool", "args_not_json", "args_schema_invalid",
             "args_wrong_value", "unexpected_tool_call")
S_REASONS = ("ok", "empty", "not_json", "schema_invalid", "wrong_value")
I_TYPES = ("word_count", "include_keywords", "exclude_word", "bullet_count", "lowercase", "ends_with",
           "no_commas", "paragraphs", "starts_with", "title")
I_REASONS = ("ok", "empty") + tuple(f"failed_{t}" for t in I_TYPES)


# ---------------------------------------------------------------- shared

def is_free_text(prop: dict | None) -> bool:
    """A free-text string field: a string type with no enum, pattern or format."""
    if not prop:
        return False
    types = prop.get("type")
    types = types if isinstance(types, list) else [types]
    return "string" in types and not any(k in prop for k in ("enum", "pattern", "format"))


def _collapse(s: str) -> str:
    return " ".join(s.split()).lower()


def _norm_equal(expected, got, prop: dict | None = None) -> bool:
    """prop is the field's JSON schema. Free-text strings: trimmed, internal whitespace collapsed,
    case-insensitive. Enum / pattern / date strings (ids, codes, dates): exact; dates by ISO equality."""
    if expected is None:
        return got is None
    if isinstance(expected, bool) or isinstance(got, bool):
        return isinstance(expected, bool) and isinstance(got, bool) and expected == got
    if isinstance(expected, (int, float)):
        return isinstance(got, (int, float)) and abs(expected - got) <= 1e-6
    if isinstance(expected, str):
        if not isinstance(got, str):
            return False
        if prop and prop.get("format") == "date":
            try:
                return date.fromisoformat(got) == date.fromisoformat(expected)
            except ValueError:
                return False
        return _collapse(got) == _collapse(expected) if is_free_text(prop) else got == expected
    if isinstance(expected, list):
        if not isinstance(got, list) or len(got) != len(expected):
            return False
        item_prop = (prop or {}).get("items")
        rest = list(got)
        for e in expected:
            j = next((i for i, g in enumerate(rest) if _norm_equal(e, g, item_prop)), None)
            if j is None:
                return False
            rest.pop(j)
        return True
    return expected == got


def _fields_equal(expected: dict, got: dict, schema: dict, keys) -> bool:
    props = schema.get("properties", {})
    return all(_norm_equal(expected[k], got.get(k), props.get(k)) for k in keys)


def _valid(schema: dict, value) -> bool:
    return Draft202012Validator(schema).is_valid(value)


# ---------------------------------------------------------------- T

def check_T(item: dict, tool_calls: list, library: dict) -> tuple[bool, str]:
    exp = item["expected"]
    calls = tool_calls or []
    if exp["tool"] is None:
        return (True, "ok") if not calls else (False, "unexpected_tool_call")
    if not calls:
        return False, "no_tool_call"
    if len(calls) > 1:
        return False, "multiple_tool_calls"
    call = calls[0]
    if call.get("name") != exp["tool"]:
        return False, "wrong_tool"
    raw = call.get("arguments")
    try:
        args = raw if isinstance(raw, dict) else json.loads(raw if raw not in (None, "") else "{}")
    except (TypeError, json.JSONDecodeError):
        return False, "args_not_json"
    if not isinstance(args, dict) or not _valid(library[exp["tool"]]["parameters"], args):
        return False, "args_schema_invalid"
    params = library[exp["tool"]]["parameters"]
    if not _fields_equal(exp["args"], args, params, params["required"]):
        return False, "args_wrong_value"
    return True, "ok"


_LEAK_RE = re.compile(r'<\|python_tag\|>|<function[=>]|"(?:name|function)"\s*:\s*"([a-z_]+)"|\b([a-z_]+)\s*\(')


def leaked_tool_call(content: str | None, offered: list) -> bool:
    """True if a text reply contains what looks like a tool call to an offered tool, i.e. the host did not
    parse the model's tool-call output into message.tool_calls (evidence for tools_ignored)."""
    if not content:
        return False
    if "<|python_tag|>" in content or "<function" in content:
        return True
    for m in _LEAK_RE.finditer(content):
        name = m.group(1) or m.group(2)
        if name in offered:
            return True
    return False


# ---------------------------------------------------------------- S

_FENCE = re.compile(r"\A```(?:json|JSON)?[ \t]*\n(.*)\n[ \t]*```\Z", re.S)


def strip_fence(text: str) -> str:
    t = text.strip()
    m = _FENCE.match(t)
    return m.group(1).strip() if m else t


def check_S(item: dict, content: str | None, strict: bool = False) -> tuple[bool, str]:
    if not content or not content.strip():
        return False, "empty"
    text = content.strip() if strict else strip_fence(content)
    try:
        val = json.loads(text)
    except json.JSONDecodeError:
        return False, "not_json"
    if not _valid(item["schema"], val):
        return False, "schema_invalid"
    if not _fields_equal(item["expected"], val, item["schema"], item["expected"]):
        return False, "wrong_value"
    return True, "ok"


# ---------------------------------------------------------------- I

_WORD = re.compile(r"[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*")
_BULLET = re.compile(r"^\s*[-*•]\s+\S")
_DIVIDER = re.compile(r"^\s*\*\*\*\s*$", re.M)


def word_count(text: str) -> int:
    return len(_WORD.findall(text))


def _has_word(text: str, w: str) -> bool:
    return re.search(r"(?<![A-Za-z0-9])" + re.escape(w) + r"(?![A-Za-z0-9])", text, re.I) is not None


def check_constraint(c: dict, text: str) -> bool:
    t = c["type"]
    if t == "word_count":
        return c["min"] <= word_count(text) <= c["max"]
    if t == "include_keywords":
        return all(_has_word(text, k) for k in c["keywords"])
    if t == "exclude_word":
        return not _has_word(text, c["word"])
    if t == "bullet_count":
        return sum(bool(_BULLET.match(line)) for line in text.splitlines()) == c["n"]
    if t == "lowercase":
        return any(ch.isalpha() for ch in text) and text == text.lower()
    if t == "ends_with":
        return text.rstrip().lower().endswith(c["phrase"].lower())
    if t == "no_commas":
        return "," not in text and "，" not in text
    if t == "paragraphs":
        return sum(bool(p.strip()) for p in _DIVIDER.split(text)) == c["n"]
    if t == "starts_with":
        m = re.match(r"[\s*_#>\"'“]*([A-Za-z]+)", text)
        return bool(m) and m.group(1).lower() == c["word"].lower()
    if t == "title":
        return re.search(r"<<[^<>\n]+>>", text) is not None
    raise KeyError(t)


def check_I(item: dict, content: str | None) -> tuple[bool, str, list]:
    if not content or not content.strip():
        return False, "empty", []
    results = [check_constraint(c, content) for c in item["constraints"]]
    first_fail = next((c["type"] for c, ok in zip(item["constraints"], results) if not ok), None)
    return (first_fail is None), ("ok" if first_fail is None else f"failed_{first_fail}"), results
