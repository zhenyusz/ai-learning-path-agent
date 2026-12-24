"""Run the AI Learning Path Agent test cases against the live Dify API.

Needs Python 3.9+ and no extra packages. Reads the key from DIFY_API_KEY.

    python3 tests/run_tests.py            run every case
    python3 tests/run_tests.py --only 5   run case 5

Each full run uses 7 workflow runs. The 3 cases that expect an error stop
before the workflow starts. Responses are saved in tests/results/.
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
BASE_URL = os.environ.get("DIFY_BASE_URL", "https://api.dify.ai/v1").rstrip("/")


def approved_sources():
    """Map each topic ID to its source link, read from the knowledge files."""
    sources = {}
    for path in (HERE.parent / "knowledge").glob("*.txt"):
        for block in path.read_text(encoding="utf-8").split("\n\n"):
            topic = re.search(r"^Topic ID: (.+)$", block, re.MULTILINE)
            source = re.search(r"^Source: (.+)$", block, re.MULTILINE)
            if topic and source:
                sources[topic.group(1).strip()] = source.group(1).strip()
    return sources


def call(inputs, key):
    body = json.dumps({"inputs": inputs, "response_mode": "blocking", "user": "test-runner"})
    request = urllib.request.Request(
        BASE_URL + "/workflows/run",
        data=body.encode("utf-8"),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "learning-path-tests/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        try:
            return error.code, json.loads(text)
        except ValueError:
            return error.code, {"code": "not_json", "message": text[:300]}


def check(case, http, body, sources):
    """Return a list of problems. An empty list means the case passed."""
    expect = case["expect"]
    if http != expect["http"]:
        return [f"expected HTTP {expect['http']}, got {http}: {body.get('message', '')}"]
    if "code" in expect:
        return [] if body.get("code") == expect["code"] else [f"expected code {expect['code']}, got {body.get('code')}"]

    data = body.get("data") or {}
    if data.get("status") != "succeeded":
        return [f"workflow run {data.get('status')}: {data.get('error')}"]

    out = data.get("outputs") or {}
    allowed = expect["status"] if isinstance(expect["status"], list) else [expect["status"]]
    if out.get("status") not in allowed:
        return [f"expected status {' or '.join(allowed)}, got {out.get('status')}: {out.get('summary')}"]

    path, quiz = out.get("learning_path") or [], out.get("readiness_check") or []
    if out["status"] == "not_covered":
        return ["a declined request should have no learning path"] if path else []

    problems = []
    if not 1 <= len(path) <= 5:
        problems.append(f"expected 1 to 5 steps, got {len(path)}")
    if len(quiz) != 3:
        problems.append(f"expected 3 questions, got {len(quiz)}")
    for step in path:
        if sources.get(step["topic_id"]) != step["source_url"]:
            problems.append(f"{step['topic_id']} does not match an approved source")
    prefix = expect.get("topic_prefix", "")
    if any(not item["topic_id"].startswith(prefix) for item in path + quiz):
        problems.append(f"found a topic outside {prefix}")
    needed = expect.get("must_include")
    if needed and needed not in [step["topic_id"] for step in path]:
        problems.append(f"path is missing {needed}")
    return problems


def main():
    parser = argparse.ArgumentParser(description="Test the AI Learning Path Agent.")
    parser.add_argument("--only", type=int, help="run one case by number")
    args = parser.parse_args()

    key = os.environ.get("DIFY_API_KEY", "").strip()
    if not key:
        sys.exit("Set DIFY_API_KEY first. See docs/tutorial.md, step 1.")

    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    sources = approved_sources()
    RESULTS.mkdir(exist_ok=True)
    failed = ran = 0
    for number, case in enumerate(cases, 1):
        if args.only and number != args.only:
            continue
        ran += 1
        started = time.time()
        try:
            http, body = call(case["inputs"], "app-wrong-key" if case.get("bad_key") else key)
            problems = check(case, http, body, sources)
        except OSError as error:
            http, body, problems = 0, {}, [f"could not reach {BASE_URL}: {error}"]
        record = {"case": case["name"], "inputs": case["inputs"], "http_status": http, "response": body}
        (RESULTS / f"{number:02d}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"{'FAIL' if problems else 'PASS'}  {number:2d}. {case['name']} ({time.time() - started:.1f}s)")
        for problem in problems:
            print(f"        {problem}")
        failed += bool(problems)
    print(f"\n{ran - failed} of {ran} passed. Responses are in tests/results/.")
    sys.exit(1 if failed or not ran else 0)


if __name__ == "__main__":
    main()
