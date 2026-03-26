from pydantic import BaseModel, Field
from typing import Optional


# ── Request models ──────────────────────────────────────────────────────────

class CreateIssueRequest(BaseModel):
    title: str = Field(..., min_length=1, description="Issue title")
    body: Optional[str] = Field(None, description="Issue description (markdown supported)")
    labels: Optional[list[str]] = Field(default=[], description="Labels to attach")
    assignees: Optional[list[str]] = Field(default=[], description="GitHub usernames to assign")


class CreatePRRequest(BaseModel):
    title: str = Field(..., min_length=1, description="Pull request title")
    body: Optional[str] = Field(None, description="PR description")
    head: str = Field(..., description="Branch with your changes (e.g. 'feature/my-branch')")
    base: str = Field(default="main", description="Branch to merge into")
    draft: bool = Field(default=False, description="Open as a draft PR")


# ── Response models ──────────────────────────────────────────────────────────

class RepoSummary(BaseModel):
    id: int
    name: str
    full_name: str
    private: bool
    description: Optional[str]
    html_url: str
    stargazers_count: int
    forks_count: int
    open_issues_count: int
    language: Optional[str]
    default_branch: str


class IssueSummary(BaseModel):
    id: int
    number: int
    title: str
    state: str
    html_url: str
    body: Optional[str]
    labels: list[str]
    created_at: str
    updated_at: str


class CommitSummary(BaseModel):
    sha: str
    message: str
    author: str
    date: str
    html_url: str


class PRSummary(BaseModel):
    id: int
    number: int
    title: str
    state: str
    html_url: str
    head: str
    base: str
    draft: bool
    created_at: str
