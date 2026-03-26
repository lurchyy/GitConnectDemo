import httpx
import os
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()

GITHUB_API_BASE = "https://api.github.com"


def get_github_client() -> httpx.AsyncClient:
    """
    Returns an authenticated async HTTP client for GitHub API calls.
    Token is loaded from the GITHUB_PAT environment variable — never hardcoded.
    """
    token = os.getenv("GITHUB_PAT")
    if not token:
        raise HTTPException(
            status_code=401,
            detail="GITHUB_PAT environment variable is not set. Please configure your Personal Access Token.",
        )

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    return httpx.AsyncClient(base_url=GITHUB_API_BASE, headers=headers, timeout=10.0)


async def github_request(method: str, path: str, **kwargs):
    """
    Makes a GitHub API request and handles common HTTP errors uniformly.
    """
    async with get_github_client() as client:
        response = await client.request(method, path, **kwargs)

    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Invalid or expired GitHub token.")
    if response.status_code == 403:
        raise HTTPException(status_code=403, detail="GitHub API rate limit exceeded or insufficient permissions.")
    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="GitHub resource not found. Check owner/repo/username.")
    if response.status_code == 422:
        raise HTTPException(status_code=422, detail=f"Validation error from GitHub: {response.json()}")
    if not response.is_success:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"GitHub API error: {response.text}",
        )

    return response.json()
