from collections import Counter

import httpx

from .config import settings
from .schemas import ActivityStats, RepoStats

BASE_URL = "https://api.github.com"


def _headers() -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    return headers


def _format_event(event: dict) -> str:
    etype = event.get("type", "")
    repo = event.get("repo", {}).get("name", "unknown")
    payload = event.get("payload", {})

    if etype == "PushEvent":
        commits = len(payload.get("commits", []))
        return f"Pushed {commits} commit(s) to {repo}"
    if etype == "CreateEvent":
        ref_type = payload.get("ref_type", "")
        ref = payload.get("ref", "")
        return f"Created {ref_type} '{ref}' in {repo}" if ref else f"Created {ref_type} in {repo}"
    if etype == "PullRequestEvent":
        action = payload.get("action", "")
        pr_title = payload.get("pull_request", {}).get("title", "")
        return f"PR {action}: '{pr_title}' in {repo}"
    if etype == "IssuesEvent":
        action = payload.get("action", "")
        title = payload.get("issue", {}).get("title", "")
        return f"Issue {action}: '{title}' in {repo}"
    if etype == "WatchEvent":
        return f"Starred {repo}"
    if etype == "ForkEvent":
        return f"Forked {repo}"
    if etype == "IssueCommentEvent":
        return f"Commented on an issue in {repo}"
    return f"{etype} in {repo}"


def fetch_activity(username: str) -> ActivityStats:
    with httpx.Client(headers=_headers(), timeout=10) as client:
        # User profile
        user_resp = client.get(f"{BASE_URL}/users/{username}")
        if user_resp.status_code == 404:
            raise ValueError(f"GitHub user '{username}' not found.")
        user_resp.raise_for_status()
        user = user_resp.json()

        # All public repos
        repos_resp = client.get(
            f"{BASE_URL}/users/{username}/repos",
            params={"per_page": 100, "sort": "pushed"},
        )
        repos_resp.raise_for_status()
        repos = repos_resp.json()

        # Recent public events
        events_resp = client.get(
            f"{BASE_URL}/users/{username}/events/public",
            params={"per_page": 30},
        )
        events_resp.raise_for_status()
        events = events_resp.json()

    # Aggregate stats
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    lang_counter = Counter(
        r["language"] for r in repos if r.get("language")
    )
    top_language = lang_counter.most_common(1)[0][0] if lang_counter else None

    top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:5]
    top_repos_out = [
        RepoStats(
            name=r["name"],
            stars=r.get("stargazers_count", 0),
            forks=r.get("forks_count", 0),
            language=r.get("language"),
            description=r.get("description"),
        )
        for r in top_repos
    ]

    recent_events = [_format_event(e) for e in events[:10]]

    return ActivityStats(
        username=user["login"],
        name=user.get("name"),
        avatar_url=user.get("avatar_url", ""),
        public_repos=user.get("public_repos", 0),
        followers=user.get("followers", 0),
        following=user.get("following", 0),
        total_stars=total_stars,
        top_language=top_language,
        languages=dict(lang_counter.most_common()),
        top_repos=top_repos_out,
        recent_events=recent_events,
    )
