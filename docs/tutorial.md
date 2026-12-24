# Get a learning path from the API

In this tutorial, you call the AI Learning Path Agent from your terminal, read its response and handle errors. At the end, you have a short Python script that prints a learning path.

**You need:** a terminal with `curl`, Python 3.9 or later, and an API key for the agent. No extra Python packages are required.

## 1. Store your API key

The agent is a Dify workflow. Each Dify app has its own API keys, and a key works only for the app it was created in.

1. In Dify, open the app and go to its API access page.
2. Create a new secret key and copy it. Dify shows the full key only once.
3. Save it as an environment variable:

   macOS or Linux:

   ```bash
   read -rs DIFY_API_KEY && export DIFY_API_KEY
   ```

   Windows PowerShell:

   ```powershell
   $env:DIFY_API_KEY = Read-Host "API key" -MaskInput
   ```

   Paste the key and press Enter. Nothing appears on screen. `-MaskInput` needs PowerShell 7.1 or later.

The variable lasts until you close the terminal window. Never put the key in your code, in a public repository or in a web page. Anyone who has it can use your quota.

## 2. Send your first request

This request asks for a beginner path for a developer who wants to work with geospatial APIs. The command is for macOS, Linux or Git Bash. On Windows PowerShell, skip to [step 4](#4-print-the-learning-path-with-python).

```bash
curl -sS -X POST 'https://api.dify.ai/v1/workflows/run' \
  -H "Authorization: Bearer $DIFY_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "inputs": {
      "domain": "geospatial_apis",
      "role": "developer",
      "experience_level": "beginner",
      "goal": "Make a first request and read the GeoJSON response"
    },
    "response_mode": "blocking",
    "user": "tutorial-user"
  }'
```

In `blocking` mode, the API waits for the workflow to finish and then sends the whole result.

### Inputs

| Field | Required | Allowed values |
|---|---|---|
| `domain` | Yes | `saas_onboarding`, `geospatial_apis` |
| `role` | Yes | `evaluator`, `admin`, `gis_analyst`, `developer` |
| `experience_level` | Yes | `beginner`, `intermediate`, `advanced` |
| `goal` | No | Text, up to 500 characters |

`user` is also required, outside `inputs`. It is any ID you choose for the person making the request. Use an internal ID, not a name or email address.

## 3. Read the response

This is a real response, shortened to one question and one step. The IDs are removed, and your wording will vary from run to run.

```json
{
  "task_id": "…",
  "workflow_run_id": "…",
  "data": {
    "status": "succeeded",
    "outputs": {
      "status": "ok",
      "domain": "geospatial_apis",
      "role": "developer",
      "experience_level": "beginner",
      "summary": "This path is for a beginner developer who wants to make a first request to a geospatial API and read the GeoJSON that comes back. It covers finding the right endpoint, reading a Feature and checking coordinate order.",
      "readiness_check": [
        {
          "question": "A Point you wrote as [48.85, 2.35] is meant to be in Paris, but it shows up in the wrong part of the world. What is the most likely cause?",
          "options": {
            "A": "The height element is missing",
            "B": "The coordinates should be in meters",
            "C": "The media type is wrong",
            "D": "Latitude and longitude are swapped"
          },
          "correct_option": "D",
          "explanation": "GeoJSON positions are longitude then latitude, and swapping them puts the point in the wrong place.",
          "topic_id": "GEO-04"
        }
      ],
      "learning_path": [
        {
          "step": 1,
          "title": "Find the items endpoint in the API description",
          "objective": "You can find a dataset's items endpoint on a server's /openapi page and list its query parameters.",
          "task": "Open a server's /openapi page, find the items endpoint for one dataset under /collections and list its query parameters. If the Swagger page allows it, send a test request.",
          "topic_id": "GEO-02",
          "source_url": "https://docs.pygeoapi.io/en/latest/openapi.html"
        }
      ]
    }
  }
}
```

The full response also has:

- `sources`, inside `outputs`: each cited topic once, with its title and link.
- `dropped_items`, inside `outputs`: how many questions and steps were removed because they were incomplete or cited a topic that was not retrieved.
- `error`, `elapsed_time` and `total_tokens`, inside `data`: details of the run. `error` is `null` when the run succeeds.

There are two `status` fields, and they answer different questions:

| Field | Question it answers | Values to expect |
|---|---|---|
| `data.status` | Did the workflow run? | `succeeded`, `failed` |
| `data.outputs.status` | Did the agent find an answer? | `ok`, `not_covered`, `error` |

Always check both. A request the agent declines still counts as a successful run.

## 4. Print the learning path with Python

Save this as `learning_path.py`:

```python
import json
import os
import sys
import urllib.error
import urllib.request

payload = {
    "inputs": {
        "domain": "geospatial_apis",
        "role": "developer",
        "experience_level": "beginner",
        "goal": "Make a first request and read the GeoJSON response",
    },
    "response_mode": "blocking",
    "user": "tutorial-user",
}

request = urllib.request.Request(
    "https://api.dify.ai/v1/workflows/run",
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {os.environ['DIFY_API_KEY']}",
        "Content-Type": "application/json",
        "User-Agent": "learning-path-tutorial/1.0",
    },
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        data = json.load(response)["data"]
except urllib.error.HTTPError as error:
    sys.exit(f"Request rejected ({error.code}): {error.read().decode()}")

# Check 1: did the workflow run?
if data["status"] != "succeeded":
    sys.exit(f"The workflow did not finish: {data['error']}")

# Check 2: did the agent find an answer?
result = data["outputs"]
if result["status"] != "ok":
    sys.exit(f"No learning path: {result.get('summary', result['status'])}")

print(result["summary"], "\n")
for step in result["learning_path"]:
    print(f"{step['step']}. {step['title']}")
    print(f"   Goal: {step['objective']}")
    print(f"   Task: {step['task']}")
    print(f"   Source: {step['source_url']}\n")
```

Run it with `python3 learning_path.py`, or `python learning_path.py` on Windows. You should see a numbered list of steps, each with a source link.

## 5. Try a request the agent should decline

Change `goal` to something the sources do not cover:

```json
"goal": "Set up payroll and tax withholding for a new office"
```

Run the script again. The agent should return `not_covered` with a short reason, not an invented path.

## Fix common errors

A rejected request returns an HTTP error with a JSON body that has `code`, `message` and `status`. This is the real response to a request with `domain` set to `cooking`:

```json
{
  "code": "invalid_param",
  "message": "domain in input form must be one of the following: ['saas_onboarding', 'geospatial_apis']",
  "status": 400
}
```

| What you see | Likely cause | What to do |
|---|---|---|
| 401 `unauthorized` | The key is missing, wrong or deleted | Set `DIFY_API_KEY` again, or create a new key |
| 400 `invalid_param` | A required field is missing or a value is not allowed | Read `message`. It names the field |
| 400 `not_workflow_app` | The key belongs to a different type of Dify app | Create the key inside this app |
| 400 `provider_not_initialize` | No model credentials are set in Dify | Add them in Dify's model provider settings |
| 400 `provider_quota_exceeded` | The model provider quota is used up | Add quota, or use another provider |
| 429 | Too many requests, or the plan's run limit is reached | Read `code`. If there is a `Retry-After` header, wait that many seconds |
| 200 with `data.status` set to `failed` | A step inside the workflow failed | Read `data.error`, then open the run's log in Dify |
| The connection closes before you get a reply | The run took too long for `blocking` mode on Dify Cloud | Set `response_mode` to `streaming` |

In `streaming` mode, the API sends server-sent events as the workflow runs. The final result is in the `workflow_finished` event. Errors arrive inside the stream while the HTTP status stays 200, so check each event.

## Next steps

- Change `role` and `experience_level`, and compare the paths you get.
- Run the full test set with `python3 tests/run_tests.py`.
- Read Dify's [Run Workflow reference](https://docs.dify.ai/en/api-reference/workflow-runs/run-workflow.md) for every field.
