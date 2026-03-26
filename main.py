from fastapi import FastAPI
import repos
import issues
import commits

app = FastAPI(
    title="GitHub Cloud Connector",
    description="A connector to interact with the GitHub API — fetch repos, manage issues, and view commits.",
    version="1.0.0",
)

app.include_router(repos.router, prefix="/repos", tags=["Repositories"])
app.include_router(issues.router, prefix="/issues", tags=["Issues"])
app.include_router(commits.router, prefix="/commits", tags=["Commits"])


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "GitHub Cloud Connector is running."}
