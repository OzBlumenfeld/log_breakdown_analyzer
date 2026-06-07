# Apache Log Parser

Reads an Apache access log and produces a percentage breakdown of requests by
Country, OS, and Browser. See [DESIGN.md](DESIGN.md) for the design rationale.

## Setup

Requires Python 3.14+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

## Data

Place the following files under `data/`:

- `apache_log.txt` — the Apache access log to analyze
- `GeoLite2-Country.mmdb` — MaxMind GeoLite2 Country database
  ([sign up for a free download](https://www.maxmind.com/en/geolite2/signup))

## Run

```bash
uv run main.py data/apache_log.txt
```

Optional flags:

- `--format` — log format to parse (default: `apache`; only value supported today)
- `--report-type` — `top5` (top 5 values per dimension + `Other`) or `full` (every value); default: `top5`
- `--fields` — comma-separated dimensions to break down, chosen from `country,os,browser`; default: `country,os,browser`

```bash
uv run main.py data/apache_log.txt --report-type full --fields country,browser
```

The report is written to `outputs/apache_log_breakdown/`.
