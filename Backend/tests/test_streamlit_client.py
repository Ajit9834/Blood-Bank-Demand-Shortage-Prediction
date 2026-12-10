from unittest.mock import Mock, patch

import pytest

from streamlit_client import BackendAPI, BackendAPIError, normalize_api_base_url


def test_normalize_api_base_url_adds_api_prefix_once():
    assert normalize_api_base_url("https://api.example.com/") == "https://api.example.com/api"
    assert normalize_api_base_url("https://api.example.com/api/") == "https://api.example.com/api"


def test_get_json_uses_api_prefix_and_returns_payload():
    response = Mock(ok=True)
    response.json.return_value = {"status": "healthy"}

    with patch("streamlit_client.requests.request", return_value=response) as request:
        result = BackendAPI("http://localhost:8000").get_json("/health")

    assert result == {"status": "healthy"}
    assert request.call_args.args[:2] == ("GET", "http://localhost:8000/api/health")


def test_put_json_uses_inventory_update_route():
    response = Mock(ok=True)
    response.json.return_value = {"blood_group": "O+"}

    with patch("streamlit_client.requests.request", return_value=response) as request:
        result = BackendAPI("http://localhost:8000/api").put_json(
            "/inventory/O+",
            {"current_blood_stock": 50},
        )

    assert result == {"blood_group": "O+"}
    assert request.call_args.args[:2] == (
        "PUT",
        "http://localhost:8000/api/inventory/O+",
    )


def test_backend_error_includes_api_detail():
    response = Mock(ok=False, status_code=422, reason="Unprocessable Entity")
    response.json.return_value = {"detail": "Invalid blood group"}

    with patch("streamlit_client.requests.request", return_value=response):
        with pytest.raises(BackendAPIError, match="Invalid blood group"):
            BackendAPI("http://localhost:8000/api").post_json("/predict", {})


@pytest.mark.parametrize(
    "value",
    ["", "ftp://api.example.com", "https://user:pass@api.example.com", "https://api.example.com?key=value"],
)
def test_reject_invalid_api_base_urls(value):
    with pytest.raises(ValueError):
        normalize_api_base_url(value)
