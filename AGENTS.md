# Repository Guidelines

## Project Structure & Module Organization

This repository is a Python 3.11+ FastAPI task tracker used for Codex training exercises.

- `app/main.py`: HTTP routes and error responses.
- `app/schemas.py`: Pydantic request/response models and status/priority enums.
- `app/service.py`: task creation, listing, and completion logic.
- `app/store.py`: JSON persistence and numeric ID generation.
- `data/tasks.json`: sample records and runtime storage.
- `README.md`: setup instructions, lab tasks, and verification examples.

`tests/` contains API regression tests. There is no frontend asset directory. Keep route handling, validation, business logic, and persistence in their respective modules.

## Build, Test, and Development Commands

Run commands from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

These create an isolated environment, install dependencies, and start the development server. On macOS/Linux, use `.venv/bin/python`. No separate build step is required. Explore the API at `http://127.0.0.1:8000/docs`.

```powershell
curl.exe http://127.0.0.1:8000/health
curl.exe "http://127.0.0.1:8000/tasks?status=open"
curl.exe "http://127.0.0.1:8000/tasks?q=launch"
```

## Coding Style & Naming Conventions

Use four-space indentation, type annotations, and short function docstrings consistent with existing code. Use `snake_case` for functions and variables, `PascalCase` for models and enums, and `UPPER_SNAKE_CASE` for constants. Define input constraints in Pydantic models. No formatter or linter is currently configured.

## Testing Guidelines

Run `.\.venv\Scripts\python.exe -m unittest discover -s tests -v` for automated API regression tests. Tests use standard-library `unittest`, a temporary local server, and isolated in-memory task fixtures. No additional test dependencies or coverage threshold are configured. Name test files `tests/test_*.py`. Use the README's HTTP scenarios for additional verification. Verify persistence with subsequent GET requests and preserve existing user records.

## Commit & Pull Request Guidelines

History uses short, descriptive subjects, including `Add Codex task tracker lab` and a `docs:` prefix; no strict convention is established. Use concise, action-oriented commit messages. PRs should describe the behavior changed, verification performed, and relevant issues. Inspect `git diff` before committing and exclude unrelated runtime data changes and `.venv/`.

## Lab-Specific Guidance

Status filtering, completion persistence, and case-insensitive search have regression coverage. The README describes the original lab exercises. Address issues only within the requested task scope; distinguish intended behavior from observed behavior when reporting results.
