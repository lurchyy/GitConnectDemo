# GitHub Cloud Connector

A lightweight **FastAPI** backend that connects to the GitHub API, exposing clean REST endpoints for repositories, issues, commits, and pull requests.

---

## Features

| Category | Endpoints |
|---|---|
| Repositories | List user repos, list org/user repos, get single repo |
| Issues | List issues, create issue, close issue |
| Commits | Fetch commits (by branch) |
| Pull Requests | Create a pull request *(bonus)* |

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/github-connector.git
cd github-connector
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure your GitHub token

Generate a Personal Access Token at **GitHub → Settings → Developer Settings → Personal Access Tokens → Fine-grained tokens**.

Required scopes: `repo`, `read:org`

```bash
cp .env.example .env
# Edit .env and paste your token
```

```env
GITHUB_PAT=ghp_xxxxxxxxxxxxxxxxxxxx
```

> ⚠️ Never commit `.env` to version control.

---

## Running the server

```bash
python run.py
```

The API will be available at `http://localhost:8000`.

Interactive docs (Swagger UI): `http://localhost:8000/docs`

---

## API Endpoints

### Health

| Method | Path | Description |
|---|---|---|
| GET | `/` | Health check |

### Repositories

| Method | Path | Description |
|---|---|---|
| GET | `/repos/user` | List repos for the authenticated user |
| GET | `/repos/{owner}` | List repos for any user/org |
| GET | `/repos/{owner}/{repo}` | Get a single repo |

**Query params for listing:** `visibility`, `per_page`, `page`

### Issues

| Method | Path | Description |
|---|---|---|
| GET | `/issues/{owner}/{repo}` | List issues (filter by state: open/closed/all) |
| POST | `/issues/{owner}/{repo}` | Create a new issue |
| PATCH | `/issues/{owner}/{repo}/{number}/close` | Close an issue |

**Create issue body:**
```json
{
  "title": "Bug: login fails on mobile",
  "body": "Steps to reproduce...",
  "labels": ["bug"],
  "assignees": ["username"]
}
```

### Commits

| Method | Path | Description |
|---|---|---|
| GET | `/commits/{owner}/{repo}` | Fetch recent commits |

**Query params:** `branch`, `per_page`, `page`

### Pull Requests *(Bonus)*

| Method | Path | Description |
|---|---|---|
| POST | `/commits/{owner}/{repo}/pull-requests` | Create a pull request |

**Create PR body:**
```json
{
  "title": "feat: add login page",
  "body": "This PR adds the login page.",
  "head": "feature/login",
  "base": "main",
  "draft": false
}
```

---

## Example Requests

```bash
# List your repos
curl http://localhost:8000/repos/user

# List issues in a public repo
curl "http://localhost:8000/issues/microsoft/vscode?state=open&per_page=5"

# Create an issue
curl -X POST http://localhost:8000/issues/your-username/your-repo \
  -H "Content-Type: application/json" \
  -d '{"title": "Test issue", "body": "Created via GitHub Connector"}'

# Fetch commits on a branch
curl "http://localhost:8000/commits/torvalds/linux?branch=master&per_page=5"
```

---

## Project Structure

```
github-connector/
├── app/
│   ├── main.py            # FastAPI app & router registration
│   ├── github_client.py   # Authenticated HTTP client + error handling
│   ├── schemas.py         # Pydantic request/response models
│   └── routers/
│       ├── repos.py        # /repos endpoints
│       ├── issues.py       # /issues endpoints
│       └── commits.py      # /commits + PR endpoints
├── run.py                 # Uvicorn entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

## Error Handling

All GitHub API errors are translated into meaningful HTTP responses:

| Scenario | Status |
|---|---|
| Missing / invalid token | 401 |
| Rate limit exceeded | 403 |
| Repo / user not found | 404 |
| Invalid request body | 422 |
