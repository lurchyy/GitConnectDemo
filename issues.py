from fastapi import APIRouter, Query
from typing import Optional
from github_client import github_request
from schemas import CreateIssueRequest, IssueSummary

router = APIRouter()


def _parse_issue(i: dict) -> IssueSummary:
    return IssueSummary(
        id=i["id"],
        number=i["number"],
        title=i["title"],
        state=i["state"],
        html_url=i["html_url"],
        body=i.get("body"),
        labels=[label["name"] for label in i.get("labels", [])],
        created_at=i["created_at"],
        updated_at=i["updated_at"],
    )


@router.get("/{owner}/{repo}", summary="List issues in a repository")
async def list_issues(
    owner: str,
    repo: str,
    state: Optional[str] = Query("open", enum=["open", "closed", "all"]),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
) -> list[IssueSummary]:
    """
    Lists issues for the given repository. Filters pull requests out automatically.
    """
    data = await github_request(
        "GET",
        f"/repos/{owner}/{repo}/issues",
        params={"state": state, "per_page": per_page, "page": page},
    )
    # GitHub's issues endpoint includes PRs — filter them out
    return [_parse_issue(i) for i in data if "pull_request" not in i]


@router.post("/{owner}/{repo}", summary="Create an issue in a repository", status_code=201)
async def create_issue(
    owner: str,
    repo: str,
    payload: CreateIssueRequest,
) -> IssueSummary:
    """
    Opens a new issue in the specified repository.
    """
    body = payload.model_dump(exclude_none=True)
    data = await github_request("POST", f"/repos/{owner}/{repo}/issues", json=body)
    return _parse_issue(data)


@router.patch("/{owner}/{repo}/{issue_number}/close", summary="Close an issue")
async def close_issue(owner: str, repo: str, issue_number: int) -> IssueSummary:
    """
    Closes an open issue by its number.
    """
    data = await github_request(
        "PATCH",
        f"/repos/{owner}/{repo}/issues/{issue_number}",
        json={"state": "closed"},
    )
    return _parse_issue(data)
