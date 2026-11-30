"""
Re-score the tool-calling examples in ../examples/ with the study's own checker (fidelity_checkers.check_T)
and compare against the result logged on the original run.

For every examples/<host>/example_*/ directory this reads three local files and nothing else:
  original_*_logged_fields.json   item_id, the tool_calls the runner logged, and the logged pass/fail_reason
  rerun_2026-11-05_raw_response.json   the full response body from the 2026-11-05 re-run (if it has one)
  fidelity_items_v1.json (this folder) the frozen item, its expected call, and the tool schemas

It makes no network requests and reads no credentials.

Usage (from this folder):
  python -m venv .venv && .venv/bin/pip install -r requirements.txt
  .venv/bin/python check_examples.py
"""
from __future__ import annotations

import json
from pathlib import Path

from fidelity_checkers import check_T

HERE = Path(__file__).parent
EXAMPLES = HERE.parent / "examples"


def norm_calls(raw: list | None) -> list:
    """Same normalisation as the study's runner: OpenAI-format tool_calls -> [{name, arguments}]."""
    return [{"name": (c.get("function") or {}).get("name"),
             "arguments": (c.get("function") or {}).get("arguments")} for c in raw or []]


def rerun_calls(path: Path):
    """(status, tool_calls) from a 2026-11-05 re-run file; status is 'ok' or a short reason it can't be scored."""
    if not path.exists():
        return "no re-run file", None
    d = json.loads(path.read_text(encoding="utf-8"))
    if d.get("http_status") != 200:
        return f"HTTP {d.get('http_status')}", None
    body = json.loads(d["body_text"])
    if "choices" not in body:
        code = (body.get("error") or {}).get("code")
        return f"HTTP 200 with error body, code {code}", None
    return "ok", (body["choices"][0].get("message") or {}).get("tool_calls")


def main() -> None:
    items = json.loads((HERE / "fidelity_items_v1.json").read_text(encoding="utf-8"))
    by_id = {it["item_id"]: it for it in items["T"]}
    library = items["tool_library"]
    rows, mismatches = [], 0
    for ex in sorted(EXAMPLES.glob("*/example_*")):
        logged = json.loads(next(ex.glob("original_*_logged_fields.json")).read_text(encoding="utf-8"))
        item = by_id[logged["item_id"]]
        if logged["fail_reason"] == "api_error":
            orig = "api_error (no reply to score)"
        else:
            ok, why = check_T(item, norm_calls(logged["tool_calls_raw"]), library)
            orig = f"{'PASS' if ok else 'FAIL'} {why}"
            if (ok, why) != (logged["pass"], logged["fail_reason"]):
                mismatches += 1
                orig += f"  <-- logged {logged['pass']} {logged['fail_reason']}"
        status, calls = rerun_calls(ex / "rerun_2026-11-05_raw_response.json")
        if status == "ok":
            ok, why = check_T(item, norm_calls(calls), library)
            rerun = f"{'PASS' if ok else 'FAIL'} {why}"
        else:
            rerun = f"not scored ({status})"
        rows.append((str(ex.relative_to(EXAMPLES)), logged["item_id"], logged["timestamp_utc"][:10], orig, rerun))
    w = max(len(r[0]) for r in rows)
    print(f"{'example':{w}}  item  run date    {'logged reply, re-scored':34s} 2026-11-05 re-run, scored")
    for path, iid, day, orig, rerun in rows:
        print(f"{path:{w}}  {iid}  {day}  {orig:34s} {rerun}")
    print(f"\n{len(rows)} examples; {mismatches} where re-scoring the logged reply disagrees with the logged result.")


if __name__ == "__main__":
    main()
