# Shelf

A small reading-list API: save links, tag them, search them, share collections.
Built with FastAPI and SQLite.

```sh
uv sync
uv run python -m app.seed --reset        # demo users and data
uv run uvicorn app.main:app --reload
uv run python -m pytest
```

## Unship

This repository is connected to [Unship](https://github.com/imshivamb/unship), which finds
unused code and retires it. `.unship/policy.yml` says what it may touch.

- `unship-scan` records traffic from the load generator and reports what is unused.
- `unship` acts on decisions made in Jira: retire, merge, restore.
- Set the repository variable `UNSHIP_ENABLED` to `false` to stop both.

To let a running Shelf report calls to tombstoned code at once, start it with
`UNSHIP_FORGE_URL`, `UNSHIP_FORGE_SECRET` and `UNSHIP_REPOSITORY` set.
