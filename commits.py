from fastapi import APIRouter, Query
from typing import Optional
from github_client import github_request
from schemas import CommitSummary, CreatePRRequest, PRSummary

router = APIRouter()


def _parse_commit(c: dict) -> CommitSummary:
    commit_data = c["commit"]
    return CommitSummary(
        sha=c["sha"],
        message=commit_data["message"].splitlines()[0],  # first line only
        author=commit_data["author"]["name"],
        date=commit_data["author"]["date"],
        html_url=c["html_url"],
    )


def _parse_pr(pr: dict) -> PRSummary:
    return PRSummary(
        id=pr["id"],
        number=pr["number"],
        title=pr["title"],
        state=pr["state"],
        html_url=pr["html_url"],
        head=pr["head"]["ref"],
        base=pr["base"]["ref"],
        draft=pr.get("draft", False),
        created_at=pr["created_at"],
    )


@router.get("/{owner}/{repo}", summary="Fetch commits from a repository")
async def list_commits(
    owner: str,
    repo: str,
    branch: Optional[str] = Query(None, description="Branch name (defaults to repo default branch)"),
    per_page: int = Query(30, ge=1, le=100),
    page: int = Query(1, ge=1),
) -> list[CommitSummary]:
    """
    Returns recent commits for the given repository and branch.
    """
    params = {"per_page": per_page, "page": page}
    if branch:
        params["sha"] = branch

    data = await github_request("GET", f"/repos/{owner}/{repo}/commits", params=params)
    return [_parse_commit(c) for c in data]


# ── Bonus: Pull Requests ─────────────────────────────────────────────────────

@router.post(
    "/{owner}/{repo}/pull-requests",
    summary="[Bonus] Create a pull request",
    status_code=201,
)
async def create_pull_request(
    owner: str,
    repo: str,
    payload: CreatePRRequest,
) -> PRSummary:
    """
    Opens a new pull request in the specified repository.
    `head` must be an existing branch; `base` is the target branch.
    """
    body = payload.model_dump(exclude_none=True)
    data = await github_request("POST", f"/repos/{owner}/{repo}/pulls", json=body)
    return _parse_pr(data)
