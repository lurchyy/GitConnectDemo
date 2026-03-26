import json
from fastapi import APIRouter, Query, Response
from typing import Optional
from github_client import github_request
from schemas import RepoSummary

router = APIRouter()


def _parse_repo(r: dict) -> RepoSummary:
    return RepoSummary(
        id=r["id"],
        name=r["name"],
        full_name=r["full_name"],
        private=r["private"],
        description=r.get("description"),
        html_url=r["html_url"],
        stargazers_count=r["stargazers_count"],
        forks_count=r["forks_count"],
        open_issues_count=r["open_issues_count"],
        language=r.get("language"),
        default_branch=r["default_branch"],
    )


@router.get("/user", summary="List repos for the authenticated user")
async def list_my_repos(
    visibility: Optional[str] = Query("all", enum=["all", "public", "private"]),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
    pretty: bool = Query(False, description="Return indented JSON for easier reading"),
):
    """
    Returns repositories belonging to the authenticated user (based on the PAT).
    """
    data = await github_request(
        "GET",
        "/user/repos",
        params={"visibility": visibility, "per_page": per_page, "page": page, "sort": "updated"},
    )
    repos = [_parse_repo(r) for r in data]
    if pretty:
        pretty_json = json.dumps([repo.model_dump() for repo in repos], indent=2)
        return Response(content=pretty_json, media_type="application/json")
    return repos


@router.get("/{owner}", summary="List repos for a user or organization")
async def list_repos_for_owner(
    owner: str,
    repo_type: Optional[str] = Query("all", enum=["all", "owner", "member", "public", "private", "forks", "sources"]),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
) -> list[RepoSummary]:
    """
    Returns public repositories for any GitHub user or organization.
    """
    data = await github_request(
        "GET",
        f"/users/{owner}/repos",
        params={"type": repo_type, "per_page": per_page, "page": page, "sort": "updated"},
    )
    return [_parse_repo(r) for r in data]


@router.get("/{owner}/{repo}", summary="Get a single repository")
async def get_repo(owner: str, repo: str) -> RepoSummary:
    """
    Returns details for a specific repository.
    """
    data = await github_request("GET", f"/repos/{owner}/{repo}")
    return _parse_repo(data)
