# GitHub Activity Tracker

A FastAPI service that fetches and analyses the public activity of any
GitHub user via the GitHub REST API — repositories, languages, stars,
followers and recent events — and displays the results in a clean
dashboard UI.

## Tech stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2
- **HTTP Client:** httpx (async-ready, used for GitHub API calls)
- **Frontend:** Vanilla HTML/CSS/JS (served by FastAPI, GitHub-inspired dark theme)
- **Testing:** Pytest + FastAPI `TestClient`, GitHub API responses mocked with `unittest.mock`

## Features

- Profile overview (name, avatar, followers, following, public repos)
- Total stars across all public repositories
- Language breakdown (how many repos per language)
- Top 5 repositories by stars with clickable links
- Last 10 public events in a human-readable format (pushes, PRs, stars, forks, etc.)
- Optional GitHub token support to raise the rate limit from 60 to 5 000 requests/hour

## API

### `GET /activity/{username}`

Returns a full activity summary for the given GitHub username.

Example response:
```json
{
  "username": "torvalds",
  "name": "Linus Torvalds",
  "avatar_url": "https://...",
  "public_repos": 10,
  "followers": 230000,
  "following": 0,
  "total_stars": 42000,
  "top_language": "C",
  "languages": {"C": 5, "Python": 3, "Shell": 2},
  "top_repos": [{"name": "linux", "stars": 41000, "forks": 7000, "language": "C", "description": "..."}],
  "recent_events": ["Pushed 3 commit(s) to torvalds/linux", "..."]
}
```

### `GET /health`

Health check — returns `{"status": "ok"}`.

## Running locally

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env          # optionally add GITHUB_TOKEN

uvicorn app.main:app --reload
```

Open `http://localhost:8000/` in a browser to use the dashboard UI.  
API docs available at `http://localhost:8000/docs`.

## Running tests

```bash
pytest
```

Tests mock all HTTP calls to the GitHub API and run fully offline.

## Project structure

```
app/
  main.py       # FastAPI app & routes
  github.py     # GitHub API client & event formatter
  schemas.py    # Pydantic response models
  config.py     # Settings (env vars)
  static/
    index.html  # dashboard frontend
tests/
  test_activity.py
```

## Possible next steps

- Contribution graph / commit frequency chart
- Compare two GitHub users side by side
- Cache responses to avoid hitting the rate limit
