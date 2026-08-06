# Contributing

## Branch model

- `main`: stable presentation-ready version.
- `develop`: integration branch.
- `feature/member1-*`, `feature/member2-*`, `feature/member3-*`: member work.
- `fix/*`: bug fixes.

Never push directly to `main`. Open pull requests into `develop`; promote `develop` to `main` after team review.

## Commit convention

```text
feat: add payer transition features
fix: prevent duplicate claim transaction aggregation
test: validate recommendation score boundaries
docs: update Power BI data dictionary
refactor: move common date parsing into src
```

## Pull request requirements

- Small, focused change.
- Clear description of business purpose.
- Evidence of successful tests.
- Before/after row counts for any join or filter.
- Documented output schema changes.
- GenAI assistance disclosed where material.

## Notebook rules

- Restart kernel and run all cells before review.
- Clear very large outputs.
- Put reusable functions in `src/`, not duplicated across notebooks.
- Do not modify another member's notebook without coordinating.
- Do not hard-code local absolute paths.
