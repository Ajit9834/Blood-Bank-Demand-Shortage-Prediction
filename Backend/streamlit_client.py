from urllib.parse import urlsplit, urlunsplit

import requests


DEFAULT_API_BASE_URL = (
    "https://blood-bank-demand-shortage-prediction-1.onrender.com/api"
)


class BackendAPIError(RuntimeError):
    pass


def normalize_api_base_url(value: str) -> str:
    parts = urlsplit(value.strip())
    if (
        parts.scheme not in {"http", "https"}
        or not parts.hostname
        or parts.username
        or parts.password
        or parts.query
        or parts.fragment
    ):
        raise ValueError("Backend API URL must be an HTTP(S) URL without credentials or query parameters.")

    path = parts.path.rstrip("/")
    if not path.endswith("/api"):
        path = f"{path}/api"
    return urlunsplit((parts.scheme, parts.netloc, path, "", ""))


class BackendAPI:
    def __init__(self, base_url: str):
        self.base_url = normalize_api_base_url(base_url)

    def get_json(self, path: str, params: dict | None = None) -> dict:
        return self._request("GET", path, params=params).json()

    def post_json(self, path: str, payload: dict | None = None) -> dict:
        return self._request("POST", path, json=payload).json()

    def put_json(self, path: str, payload: dict) -> dict:
        return self._request("PUT", path, json=payload).json()

    def get_csv(self, path: str) -> bytes:
        return self._request("GET", path).content

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        try:
            response = requests.request(
                method,
                f"{self.base_url}/{path.lstrip('/')}",
                timeout=(5, 90),
                **kwargs,
            )
        except requests.RequestException as error:
            raise BackendAPIError(f"Could not reach the FastAPI backend: {error}") from error

        if not response.ok:
            try:
                body = response.json()
            except ValueError:
                body = {}
            detail = body.get("detail", response.reason)
            raise BackendAPIError(f"Backend returned HTTP {response.status_code}: {detail}")
        return response
