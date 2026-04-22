# Social Media Engagement Engine Testing

This repository contains a unit-tested Python implementation of `EngagementEngine` and a GitHub Actions workflow that automatically runs the test suite and uploads the coverage report.

## Project Structure

```text
.
├── .github/workflows/python-tests.yml
├── engagement_engine.py
├── requirements-dev.txt
├── tests/
│   ├── conftest.py
│   └── test_engagement_engine.py
└── README.md
```

## Run Locally

```bash
python -m pip install -r requirements-dev.txt
pytest --cov=engagement_engine --cov-report=term-missing --cov-report=xml --cov-report=html
```

## CI Workflow

The GitHub Actions workflow:
- runs on every push and pull request
- installs test dependencies
- runs `pytest` with coverage
- uploads `coverage.xml` and `htmlcov/` as artifacts

## Coverage

The included test suite targets the full `EngagementEngine` behavior, including:
- interaction scoring
- verified account multiplier
- invalid and negative inputs
- engagement tiers
- penalty handling and score floor behavior

Upload this repository to GitHub, then check the **Actions** tab to confirm the workflow passes and download the coverage artifact.
