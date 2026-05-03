## What changed

## Why

## Affected layers
- [ ] Snowflake DDL (`snowflake/sql/`)
- [ ] dbt models (`dbt/`)
- [ ] CI/CD workflows (`.github/`)
- [ ] Snowpark proc / Notebook (`snowpark/`, `notebooks/`)
- [ ] Seed data (`data/`)

## Test evidence
- [ ] Render-diff in PR comment shows expected DDL change
- [ ] `dbt build --target ci` passes
- [ ] PR comment shows test summary

## Rollback plan