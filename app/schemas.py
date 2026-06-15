from pydantic import BaseModel


class RepoStats(BaseModel):
    name: str
    stars: int
    forks: int
    language: str | None
    description: str | None


class ActivityStats(BaseModel):
    username: str
    name: str | None
    avatar_url: str
    public_repos: int
    followers: int
    following: int
    total_stars: int
    top_language: str | None
    languages: dict[str, int]       # language -> number of repos
    top_repos: list[RepoStats]      # top 5 by stars
    recent_events: list[str]        # last 10 human-readable events
