from __future__ import annotations

import csv
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent

REQUIRED_DIRS = [
    ".github/workflows",
    ".github/actions",
    "dbt/snowflake_lab/models/bronze",
    "dbt/snowflake_lab/models/silver",
    "dbt/snowflake_lab/models/gold",
    "dbt/snowflake_lab/snapshots",
    "dbt/snowflake_lab/macros",
    "dbt/snowflake_lab/tests/singular",
    "snowflake/sql",
    "snowflake/scripts",
    "data/seed_csv",
    ".snowflake",
    "tests",
    "tools",
    "docs",
    "secrets",
]

REQUIRED_FILES = [
    ".gitignore",
    ".github/CODEOWNERS",
    ".github/PULL_REQUEST_TEMPLATE.md",
    "dbt/snowflake_lab/dbt_project.yml",
    "snowflake/environments.yml",
    "tools/generate_seed_csv.py",
    "data/seed_csv/customers.csv",
    "data/seed_csv/products.csv",
    "data/seed_csv/orders.csv",
    "requirements.txt",
]


class TestRepoSkeleton:
    """Lesson 00 exit criteria. Must pass before starting lesson 01."""

    @pytest.mark.parametrize("d", REQUIRED_DIRS)
    def test_required_dir_exists(self, d: str) -> None:
        assert (REPO / d).is_dir(), f"Missing directory: {d}"

    @pytest.mark.parametrize("f", REQUIRED_FILES)
    def test_required_file_exists(self, f: str) -> None:
        assert (REPO / f).is_file(), f"Missing file: {f}"

    def test_csv_row_counts(self) -> None:
        with (REPO / "data/seed_csv/customers.csv").open(encoding="utf-8") as f:
            assert sum(1 for _ in f) == 201, "customers.csv must have 200 data rows + 1 header"
        with (REPO / "data/seed_csv/products.csv").open(encoding="utf-8") as f:
            assert sum(1 for _ in f) == 51, "products.csv must have 50 data rows + 1 header"
        with (REPO / "data/seed_csv/orders.csv").open(encoding="utf-8") as f:
            assert sum(1 for _ in f) == 501, "orders.csv must have 500 data rows + 1 header"

    def test_csv_determinism(self) -> None:
        with (REPO / "data/seed_csv/customers.csv").open(encoding="utf-8") as f:
            reader = csv.DictReader(f)
            row = next(reader)
        assert row["customer_id"] == "1"
        assert row["email"] == "cust1@example.com", (
            "Determinism broken: customer 1 must always have email cust1@example.com. "
            "Re-check Faker.seed(42) and random.seed(42) in tools/generate_seed_csv.py."
        )

    def test_secrets_not_tracked(self) -> None:
        """Failsafe: nothing under secrets/ or .snowflake/ may be staged in git."""
        result = subprocess.run(
            ["git", "ls-files", "secrets/", ".snowflake/"],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        # honor .gitignore with example files, but fail if any non-ignored files are staged
        tracked = [line for line in result.stdout.splitlines() if line.strip()]
        tracked = [line for line in tracked if not ".example" in line]  # allow example files
        assert tracked == [], f"Secrets are staged in git: {tracked}"

    @pytest.mark.skipif(shutil.which("dbt") is None, reason="dbt not on PATH")
    def test_dbt_parse(self) -> None:
        result = subprocess.run(
            ["dbt", "parse", "--project-dir", str(REPO / "dbt/snowflake_lab")],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, (
            f"dbt parse failed:\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )

    @pytest.mark.skipif(
        shutil.which("snow") is None or os.getenv("SKIP_SNOW_CHECK") == "1",
        reason="snow CLI not on PATH or SKIP_SNOW_CHECK=1",
    )
    def test_snow_connection(self) -> None:
        result = subprocess.run(
            ["snow", "connection", "test", "-c", "lab_local"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, (
            f"snow connection test failed:\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
        assert "OK" in result.stdout, "Connection status not OK in snow output"