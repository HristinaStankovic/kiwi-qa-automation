# Kiwi.com QA Automation Framework

This repo contains a small UI automation framework for testing the Kiwi.com flight search flow using **Python**, **pytest**, and **Playwright**.  
The scenarios are described in Gherkin (`features/basic_search.feature`) and executed via pytest, with step definitions under `steps/` and Page Objects under `pages/`.

## Stack

- Python 3.10+ (CI uses 3.11)
- pytest
- Playwright (`pytest-playwright`)
- `pytest-bdd` (feature files + step definitions)
- HTML reports (`pytest-html`) and optional Allure
- Docker / Docker Compose
- GitHub Actions workflow for CI

---

## Project layout

```
kiwi-qa-automation/
├── features/
│   └── basic_search.feature
├── pages/
│   ├── base_page.py
│   └── homepage.py
├── steps/
│   └── basic_search_steps.py
├── tests/
│   └── test_basic_search.py
├── utils/
│   └── config.py
├── reports/
├── conftest.py
├── pytest.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## Local setup

### 1) Create and activate a virtual environment

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2) Install Playwright browsers

```bash
playwright install
```

If you want only one browser:
```bash
playwright install firefox
playwright install chromium
playwright install webkit
```

---

## Running tests

### The commands I use most often

Run the whole suite in Firefox with a visible browser window (this is what worked best on my MacBook):

```bash
pytest -v --browser firefox --headed
```

Run everything from the `tests/` folder only:

```bash
pytest -v tests/ --browser firefox --headed
```

Run only the scenarios marked as `basic_search`:

```bash
pytest -v -m basic_search --browser firefox --headed
```

Run only smoke:

```bash
pytest -v -m smoke --browser firefox --headed
```

### Headed vs headless

```bash
pytest -v --headed
```

### Browser selection

```bash
pytest -v --browser firefox
pytest -v --browser chromium
pytest -v --browser webkit
```

### Run by marker

Markers used in `features/basic_search.feature`:

- `basic_search`
- `smoke`
- `regression`
- `T1`
- `T2`
- `T3`

Examples:

```bash
pytest -v -m basic_search
pytest -v -m smoke
pytest -v -m regression
pytest -v -m T1
pytest -v -m "basic_search and regression"
pytest -v -m "regression and not T3"
```

To see all registered markers:
```bash
pytest --markers
```

### Run one specific test (node id)

When you want to run *one* test, pytest expects an exact “path::name” reference (node id).  
If you guess the class/test name and it’s not exactly the same as in the code, you’ll get:

- `ERROR: not found: ... (no name ... in any of [<Module ...>])`

The fastest way to get the correct node id is:

```bash
pytest --collect-only -q
```

Then copy/paste the exact entry you need.

Examples (these are just templates — use what `--collect-only` prints in your project):

```bash
pytest tests/test_basic_search.py::test_t1_one_way_flight_search -v --browser firefox --headed
pytest tests/test_basic_search.py::TestSomething::test_t1_one_way_flight_search -v --browser firefox --headed
```

### Run by keyword (`-k`)

```bash
pytest -v -k "one_way"
pytest -v -k "T1 or T2"
```

### “Log-friendly” runs (show last 50 lines)

Useful when the output is too noisy (especially in Docker logs):

```bash
pytest -v 2>&1 | tail -50
```

Single test + last 50 lines:

```bash
pytest tests/test_flight_search.py::TestFlightSearch::test_one_way_flight_search -v --browser firefox --headed 2>&1 | tail -50
```

You can apply the same pattern to any test node id:
```bash
pytest <node-id-here> -v --browser firefox --headed 2>&1 | tail -50
```

### Optional: parallel execution (xdist)

```bash
pytest -v -n auto
```

Note: parallel UI runs increase the chance of rate limiting / anti-bot blocks on protected sites.

---

## Reports

### HTML report

```bash
pytest -v --html=reports/report.html --self-contained-html
```

### Allure (if enabled)

```bash
pytest -v --alluredir=reports/allure-results
allure serve reports/allure-results
```

Reports are written under `reports/`.

---

## Docker

### Build

```bash
docker build -t kiwi-qa-tests .
```

### Run all tests

```bash
docker run --rm kiwi-qa-tests
```

### Run a specific marker in Docker

```bash
docker run --rm kiwi-qa-tests pytest -v -m basic_search --browser chromium
```

### Persist reports locally

```bash
docker run --rm -v "$(pwd)/reports:/app/reports" kiwi-qa-tests pytest -v --html=reports/report.html --self-contained-html
```

### Docker Compose

```bash
docker-compose up --build
```

---

## GitHub Actions (CI)

Workflow name: **QA Automation Tests**.

### When it runs

- On push to `main`, `master`, `develop`
- On pull requests targeting `main`, `master`, `develop`
- Manually (workflow dispatch) with inputs:
  - `test_marker` (optional, e.g. `smoke`, `basic_search`, `regression`, `T1`)
  - `browser` (choice: `chromium`, `firefox`, `webkit`, `all`)
- Scheduled daily at **midnight UTC** (`0 0 * * *`)

### What it does

1) **Lint job** (non-blocking checks)
- Installs `flake8`, `black`, `isort`
- Runs flake8 and black checks
- These checks are configured to not fail the workflow (they run with `continue-on-error`).

2) **Test job**
- Runs the tests on Ubuntu using Playwright
- Default browser in the matrix is currently **chromium**
- If `test_marker` input is provided, it runs:
  ```bash
  pytest -v -m "<marker>" --browser <browser> ...
  ```
- If no marker is provided, it runs `-m "basic_search"` by default
- Generates:
  - HTML report: `reports/report-<browser>.html`
  - JUnit XML: `reports/junit-<browser>.xml`
- Uploads the full `reports/` folder as an artifact (kept 30 days)

Important note: the **test run step uses `continue-on-error: true`**, so the workflow will continue and still upload reports even when tests fail.

3) **All browsers job (manual only)**
- If you start the workflow manually and choose `browser = all`, it runs a matrix across:
  - chromium
  - firefox
  - webkit

4) **Docker job**
- Runs only on push to `main`
- Builds the Docker image and executes tests in the container
- Uploads `reports/` as an artifact

5) **Summary job**
- Downloads report artifacts and generates a small pass/fail table in the GitHub Actions Summary based on the JUnit XML files.

### How to run it manually

1. Go to the repository → **Actions**
2. Open **QA Automation Tests**
3. Click **Run workflow**
4. Optionally set:
   - `test_marker` (e.g. `smoke` or `T1`)
   - `browser` (or `all`)

---

## QA Automation Test task questions and answers

This project was built as an answer to the following task (T1 – one way flight search on https://www.kiwi.com/en/). Below is how each requirement is covered in this repository.

### 1) Build the POM definition for the homepage

- The homepage model is implemented as a Page Object under:
  - `pages/homepage.py` (homepage actions and locators usage)
  - `pages/base_page.py` (shared helpers, waits, common interactions)
- Any shared configuration (base URL, timeouts, viewport, etc.) lives under `utils/config.py`.

The goal was to keep UI selectors and UI actions out of step definitions and group them into a single, readable API (the Page Object), so step files stay small and expressive.

### 2) Use the model in the Gherkin step definitions

- The scenario is described in: `features/basic_search.feature`
- Step implementations are in: `steps/basic_search_steps.py`

The steps call methods on the `HomePage` object rather than directly using raw Playwright selectors in the step file.

### 3) Define the actual step definitions

All steps for T1 are implemented in `steps/basic_search_steps.py`, following the feature file flow:

- navigate to homepage
- choose one-way
- set departure/arrival airports
- pick a departure date in the future
- uncheck the booking.com accommodation option
- click Search
- validate we landed on the results page

### 4) Use Python, pytest and Playwright

- Test execution is driven by pytest.
- Browser automation is done through Playwright (via `pytest-playwright`).
- BDD structure is handled with `pytest-bdd`.

### 5) How to run this particular test case if there are 100 tests

In practice, I run it by marker (fastest) or by node id (most precise).

Run only T1 by marker:

```bash
pytest -v -m T1 --browser firefox --headed
```

Run the whole basic search feature group:

```bash
pytest -v -m basic_search --browser firefox --headed
```

If you want to run a single test by exact node id, first list what pytest collects:

```bash
pytest --collect-only -q
```

Then copy/paste the exact node id from that output.

### 6) Dependencies required

All dependencies are pinned in `requirements.txt`. The important ones for running this project are:

- `pytest`
- `playwright`
- `pytest-playwright`
- `pytest-bdd`
- `pytest-html` (HTML report)
- `allure-pytest` (optional)
- `pytest-xdist` (optional parallel runs)
- `python-dotenv` (optional env config)

After installing Python packages, Playwright browsers must be installed once:

```bash
playwright install
```

### 7) Making it work in Docker

The repository includes a `Dockerfile` and `docker-compose.yml` for containerized execution.

Typical approach used here:
- Build an image that installs `requirements.txt`
- Install Playwright browsers inside the image
- Run pytest in the container
- Mount `reports/` so HTML reports are available on the host

Example:

```bash
docker build -t kiwi-qa-tests .
docker run --rm -v "$(pwd)/reports:/app/reports" kiwi-qa-tests pytest -v --html=reports/report.html --self-contained-html
```

Note: when running from Docker, Kiwi.com may block the container environment via Cloudflare (see “Notes from my runs” below).

### 8) Making it work on CI/CD

I implemented CI using GitHub Actions (workflow name: **QA Automation Tests**). It supports:

- Runs on push and pull requests (`main`, `master`, `develop`)
- Manual run with inputs:
  - `test_marker` (e.g. `smoke`, `basic_search`, `regression`, `T1`)
  - `browser` (`chromium`, `firefox`, `webkit`, or `all`)
- Nightly schedule (midnight UTC)
- Uploads HTML + JUnit reports as workflow artifacts

See the “GitHub Actions (CI)” section above for details on what each job does and how to trigger it.

### 9) Delivery

The intended delivery format is a public Git repository (GitHub), containing:
- source code
- `requirements.txt`
- Docker setup
- CI workflow
- README with run instructions

---

## Notes from my runs

### macOS browser behavior

On my MacBook, I could run the tests reliably only with **Firefox in headed mode**:

```bash
pytest -v --browser firefox --headed
```

### Cloudflare block when running from Docker

When running the suite from Docker, Kiwi.com sometimes returned a Cloudflare block page ("Sorry, you have been blocked / You are unable to access kiwi.com").  
That’s not a test assertion failure — it means the environment/network was denied by the site’s security layer.

What helped for debugging:
- run locally (outside Docker) to confirm the tests themselves are fine
- avoid parallel runs
- prefer headed mode while troubleshooting

If you need consistent automation against a protected production site, the proper approach is to use a dedicated test/staging environment or coordinate allowlisting with the site owner.

---

## Adding new scenarios

1. Add/edit scenarios in `features/basic_search.feature`
2. Implement/extend steps in `steps/basic_search_steps.py`
3. Keep UI actions and locators inside Page Objects (`pages/`) instead of putting selectors directly in steps
