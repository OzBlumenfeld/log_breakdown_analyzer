# Python App Design Skill

When writing or reviewing Python application code, apply the layering and naming
conventions below. They apply to any kind of app — CLI tools, libraries, services,
data pipelines — not just web backends.

---

## When to Apply Layering

Don't impose directory ceremony on small scopes. A script or single-purpose tool
with a handful of cohesive modules (e.g. `models.py`, `parser.py`, `report.py` at
the root of the package) is fine as a flat package — splitting it into
`models/`, `services/`, etc. would just be churn.

Graduate to layered subpackages once either becomes true:
- a single module accumulates multiple unrelated entities/responsibilities
  (e.g. `models.py` growing past one or two small, related types), or
- the app grows past a handful of cohesive top-level files and the flat layout
  makes it hard to find things.

---

## Layering by Purpose

Common layers and what belongs in each (use only the ones a given app needs):

- **`models/`** (or `domain/`) — data structures/entities: dataclasses, Pydantic
  models, enums. No I/O, no business logic.
- **`services/`** — business logic and orchestration. No direct I/O — depends on
  repositories/adapters for that.
- **`repositories/`** / **`adapters/`** / **`clients/`** — access to external
  systems: databases, APIs, the filesystem, network. No business logic.
- **app-specific layers** as the domain calls for them (e.g. `parsers/`,
  `lookups/` for a log-processing tool).

**Rule:** dependencies point one direction — entry point → services →
models/repositories. Repositories and adapters never depend on services.

---

## One Entity Per File, Named After the Entity

Name files after the primary class they contain, instead of stacking unrelated
types into a grab-bag module:

```
# Before — grab-bag
models.py        # ParsedRecord, GeoLocation, ClientInfo, ReportRow, ...

# After — one entity per file
models/
  parsed_record.py   # ParsedRecord
  geo_location.py    # GeoLocation
  client_info.py     # ClientInfo
  report_row.py      # ReportRow
```

The same applies to services, repositories, etc.: `user_service.py` →
`UserService`, `geo_ip_repository.py` → `GeoIpRepository`. A file's name should
tell you exactly what's inside before you open it.

---

## Example Layout

```
src/<package>/
  models/        # one file per entity: parsed_record.py, user.py, ...
  services/      # one file per cohesive responsibility
  repositories/  # external access, one per aggregate/source
  <domain>/      # app-specific layers (parsers, lookups, etc.)
  main.py        # composition / entry point only — wires layers together
```

---

## Imports & Boundaries

- Keep dependencies flowing downward: entry point → services → models/repositories.
- Never import a higher layer from a lower one (e.g. a repository must not import
  a service) — that's how circular imports creep in.

---

## Configuration

Prefer environment variables over hardcoded values for anything that can change
between environments or machines (paths, hosts, credentials, ports, feature
flags, …) — but always fall back to a sensible default when the variable isn't
set, so the app still runs out of the box.

```python
import os
from pathlib import Path

LOG_FILE = Path(os.environ.get("LOG_FILE", PROJECT_ROOT / "data" / "apache_log.txt"))
GEOIP_DATABASE = Path(os.environ.get("GEOIP_DATABASE", PROJECT_ROOT / "data" / "GeoLite2-Country.mmdb"))
```

Read env vars at the composition root (`main.py` / `config.py`), not scattered
through services and repositories — those layers should just receive the
resolved values as constructor/function arguments.

---

## Testing

Mirror the `src` layout under `tests/`: one test module per source module/entity
(`tests/models/test_parsed_record.py`, `tests/services/test_user_service.py`, …).

---

## What to Avoid

- God-files that mix multiple unrelated entities or responsibilities.
- Generic `utils.py` / `helpers.py` grab-bags — name the module after what it
  actually does or contains.
- Premature directory ceremony (`models/`, `services/`, …) for a script that's a
  handful of cohesive files.
- Circular imports between layers.
- Business logic leaking into repositories/adapters, or I/O leaking into services.

---

## Logging

- Use a logger (`logging.getLogger(__name__)`), never `print`.
- **`INFO`** — the main milestones of a run, enough that an engineer can tell
  what happened without reading the code (e.g. "parsed 12,403 lines from
  access.log", "wrote report to out/report.csv"). Log the flow, not every
  record or loop iteration — that's noise, not signal.
- **`WARNING`** — anything abnormal that the app handled or skipped (a
  malformed line, a missing lookup, a fallback path taken). Include
  enough context — line number, raw value, identifier — that an engineer can
  locate and inspect the offending data later without re-running the app.
- **`ERROR`**/`exception(...)` — failures that abort the current operation;
  include the same kind of locating context.
- `DEBUG` is fine for fine-grained detail while troubleshooting, but keep it
  off by default.