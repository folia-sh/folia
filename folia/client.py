"""HTTP client for the folia platform API."""

import json
import os
from pathlib import Path
from typing import Any, Optional

import httpx


DEFAULT_API_URL = "https://api.folia.sh"
CONFIG_DIR = Path.home() / ".folia"
AUTH_FILE = CONFIG_DIR / "auth.json"


def get_api_url() -> str:
    return os.environ.get("FOLIA_API_URL", DEFAULT_API_URL)


def get_auth_headers() -> dict[str, str]:
    """Load saved auth token from ~/.folia/auth.json."""
    if not AUTH_FILE.exists():
        return {}
    try:
        data = json.loads(AUTH_FILE.read_text())
        token = data.get("token", "")
        if token:
            return {"Authorization": f"Bearer {token}"}
    except (json.JSONDecodeError, KeyError):
        pass
    return {}


def save_auth(token: str, user: Optional[dict] = None):
    """Save auth token to ~/.folia/auth.json."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = {"token": token}
    if user:
        data["user"] = user
    AUTH_FILE.write_text(json.dumps(data, indent=2))


def clear_auth():
    """Remove saved auth token."""
    if AUTH_FILE.exists():
        AUTH_FILE.unlink()


class FoliaClient:
    """Client for the folia platform API."""

    def __init__(self, base_url: Optional[str] = None, token: Optional[str] = None):
        self.base_url = (base_url or get_api_url()).rstrip("/")
        self._token = token
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            headers = {}
            if self._token:
                headers["Authorization"] = f"Bearer {self._token}"
            else:
                headers = get_auth_headers()
            self._client = httpx.Client(
                base_url=self.base_url,
                headers=headers,
                timeout=30.0,
            )
        return self._client

    def get(self, path: str, **kwargs) -> httpx.Response:
        return self.client.get(path, **kwargs)

    def post(self, path: str, **kwargs) -> httpx.Response:
        return self.client.post(path, **kwargs)

    def put(self, path: str, **kwargs) -> httpx.Response:
        return self.client.put(path, **kwargs)

    def delete(self, path: str, **kwargs) -> httpx.Response:
        return self.client.delete(path, **kwargs)

    # -- Workspaces --

    def deploy(self, spec: dict) -> dict:
        """Deploy a workspace spec to the platform."""
        r = self.post("/v1/workspaces", json=spec)
        r.raise_for_status()
        return r.json()

    def get_workspace(self, name: str) -> dict:
        r = self.get(f"/v1/workspaces/{name}")
        r.raise_for_status()
        return r.json()

    def list_workspaces(self) -> list[dict]:
        r = self.get("/v1/workspaces")
        r.raise_for_status()
        return r.json()

    # -- Runs / Jobs --

    def list_runs(self, workspace: Optional[str] = None, limit: int = 20) -> list[dict]:
        params: dict[str, Any] = {"limit": limit}
        if workspace:
            params["workspace"] = workspace
        r = self.get("/v1/runs", params=params)
        r.raise_for_status()
        return r.json()

    def get_run(self, run_id: str) -> dict:
        r = self.get(f"/v1/runs/{run_id}")
        r.raise_for_status()
        return r.json()

    def cancel_run(self, run_id: str) -> dict:
        r = self.post(f"/v1/runs/{run_id}/cancel")
        r.raise_for_status()
        return r.json()

    def get_run_logs(self, run_id: str) -> str:
        r = self.get(f"/v1/runs/{run_id}/logs")
        r.raise_for_status()
        return r.text

    # -- Schedules --

    def list_schedules(self, workspace: Optional[str] = None) -> list[dict]:
        params = {}
        if workspace:
            params["workspace"] = workspace
        r = self.get("/v1/schedules", params=params)
        r.raise_for_status()
        return r.json()

    def create_schedule(self, schedule: dict) -> dict:
        r = self.post("/v1/schedules", json=schedule)
        r.raise_for_status()
        return r.json()

    def delete_schedule(self, schedule_id: str) -> dict:
        r = self.delete(f"/v1/schedules/{schedule_id}")
        r.raise_for_status()
        return r.json()

    # -- Catalog / Search --

    def search(self, query: str, limit: int = 20, **filters) -> dict:
        params = {"q": query, "limit": limit, **filters}
        r = self.get("/v1/search", params=params)
        r.raise_for_status()
        return r.json()

    # -- Operations --

    def list_operations(self, domain: Optional[str] = None, category: Optional[str] = None) -> list[dict]:
        params = {}
        if domain:
            params["domain"] = domain
        if category:
            params["category"] = category
        r = self.get("/v1/operations", params=params)
        r.raise_for_status()
        return r.json()

    def get_operation(self, op_id: str) -> dict:
        r = self.get(f"/v1/operations/{op_id}")
        r.raise_for_status()
        return r.json()

    # -- Profile --

    def get_profile(self) -> dict:
        r = self.get("/v1/profile")
        r.raise_for_status()
        return r.json()

    def update_profile(self, updates: dict) -> dict:
        r = self.put("/v1/profile", json=updates)
        r.raise_for_status()
        return r.json()
