# Data query tests

[![tests](https://github.com/RAJDAKASH/data-query-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/RAJDAKASH/data-query-tests/actions/workflows/tests.yml)

How do you check that a query across several data sources gives the right answer?

This sample project has a small DuckDB layer that joins a SQLite database, a Parquet file and a CSV file, plus a test suite for the ways such a layer can go wrong.

| Risk | What the tests check |
|---|---|
| Wrong answers | Results match the source rows, including nulls, exact decimals, non-English text and month boundaries |
| Hidden copies | The layer stores no tables, and source changes show up in the next query |
| Changed sources | Queries leave the files unchanged, and the database is attached read-only |
| Slow scans | The Parquet scan receives the filter and reads only the columns it needs |
| Schema changes | A renamed column or missing file raises an error, never silent nulls |

## Run it

With [uv](https://docs.astral.sh/uv/) installed:

```
uv run pytest
```

The first run downloads DuckDB's SQLite extension, so it needs internet access.

## Scope

This is a personal sample. All data is made up, and it contains no code or data from any employer.
