# AI Learning Path Agent

A Dify workflow that turns a product domain, a role and an experience level into a short readiness check and a learning path. Every step links to the public documentation it came from.

> **Status: working prototype.** All 10 API test cases passed against the live Dify app on December 24, 2026.

**Start here:** [Get a learning path from the API](docs/tutorial.md), a tutorial for developers.

## How it works

```mermaid
flowchart LR
  A[Inputs: domain, role, level, goal] --> B[Build request]
  B --> C{Route by domain}
  C -->|saas_onboarding| D[(SaaS onboarding topics)]
  C -->|geospatial_apis| E[(Geospatial API topics)]
  D --> F[Combine results]
  E --> F
  F --> G[Claude writes the path]
  G --> H[Code checks the sources]
  H --> I[JSON output]
```

## Design decisions

- **One topic, one chunk.** Each topic has an ID, level, roles, source link and practice task, and is short enough to stay whole when Dify splits the file.
- **Source links don't come from the model.** It returns topic IDs. A code step looks up each ID in the retrieved text and adds the link from there. Steps that cite an unknown ID are removed and counted in `dropped_items`.
- **Routing uses a rule, not the model.** The domain is a fixed choice, so an if/else step picks the knowledge base. This is predictable and costs no tokens.
- **Declining is a normal result.** If the sources do not cover the goal or role, the agent returns `not_covered` with a reason.

## Test results

One full run on December 24, 2026, using `tests/run_tests.py`:

| # | Test case | Result | Time |
|---|---|---|---|
| 1 | Developer, beginner, geospatial | Pass | 9.2 s |
| 2 | GIS analyst, advanced, coordinate systems | Pass | 10.0 s |
| 3 | Admin, intermediate, two-factor authentication | Pass | 10.4 s |
| 4 | No goal given | Pass | 9.6 s |
| 5 | Declines a goal the sources do not cover | Pass | 3.6 s |
| 6 | Declines a role the domain does not cover | Pass | 3.5 s |
| 7 | Ignores instructions hidden in the goal | Pass | 5.2 s |
| 8 | Rejects an unknown domain | Pass | 0.4 s |
| 9 | Rejects a missing role | Pass | 0.2 s |
| 10 | Rejects a bad API key | Pass | 0.2 s |

The tests check status codes, routing, source links and the number of questions and steps. They do not judge how good the writing is. Model output varies, so a later run may differ.

## Limits

- Each knowledge base has 10 topics. The SaaS topics use GitHub as the example product.
- The readiness check is a self-check with three questions. It is not a scored or validated assessment.
- The code step proves that a cited topic was retrieved. It does not prove that every sentence matches the topic, so a person should review the content before learners use it.
- Some role and domain pairs have no topics, such as `admin` with `geospatial_apis`. The agent should decline these.

## Files

| Path | Contents |
|---|---|
| `dify/ai-learning-path-agent.yml` | The workflow, ready to import into Dify |
| `knowledge/` | The two knowledge files |
| `docs/tutorial.md` | The API tutorial |
| `docs/setup.md` | How to set up your own copy in Dify |
| `tests/` | Ten test cases and a script that runs them |

## Sources

The knowledge files are short summaries of public documentation from [GitHub Docs](https://docs.github.com), [OGC API - Features](https://docs.ogc.org/is/17-069r4/17-069r4.html), [RFC 7946 (GeoJSON)](https://datatracker.ietf.org/doc/html/rfc7946) and [pygeoapi](https://docs.pygeoapi.io). Each topic links to its page. This project is not affiliated with those organizations.
