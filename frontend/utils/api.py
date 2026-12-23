import os
from typing import Any

import requests


API_URL = os.getenv("ROADGUARD_API_URL", "http://127.0.0.1:8000").rstrip("/")


class APIError(RuntimeError):
    """Raised when the RoadGuard API cannot provide a usable response."""


def _request(
    method: str,
    path: str,
    *,
    timeout: int,
    **kwargs: Any
) -> requests.Response:
    try:
        response = requests.request(
            method,
            f"{API_URL}/{path.lstrip('/')}",
            timeout=timeout,
            **kwargs
        )
    except requests.RequestException as error:
        raise APIError(
            "Could not connect to the RoadGuard API. Check that the backend "
            "is running and ROADGUARD_API_URL is correct."
        ) from error

    if not response.ok:
        try:
            detail = response.json().get("detail")
        except (ValueError, AttributeError):
            detail = None
        detail = detail or response.text.strip() or response.reason
        raise APIError(f"RoadGuard API returned {response.status_code}: {detail}")

    return response


def get_json(path: str, *, params: dict[str, Any] | None = None) -> dict[str, Any]:
    response = _request("GET", path, timeout=8, params=params)
    try:
        payload = response.json()
    except ValueError as error:
        raise APIError("The RoadGuard API returned invalid JSON.") from error

    if not isinstance(payload, dict):
        raise APIError("The RoadGuard API returned an unexpected response.")
    if payload.get("success") is False:
        raise APIError(payload.get("message", "The RoadGuard API request failed."))

    return payload


def inspect_image(
    filename: str,
    image: bytes,
    content_type: str,
    confidence_threshold: float = 0.01
) -> dict[str, Any]:
    response = _request(
        "POST",
        "/predict",
        timeout=120,
        params={"confidence_threshold": confidence_threshold},
        files={"file": (filename, image, content_type)}
    )
    try:
        payload = response.json()
    except ValueError as error:
        raise APIError("The RoadGuard API returned invalid JSON.") from error

    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise APIError("The RoadGuard API returned an invalid inspection result.")

    return payload


def get_image(path: str) -> bytes:
    response = _request("GET", path, timeout=15)
    if not response.content:
        raise APIError("The RoadGuard API returned an empty image.")
    if not response.headers.get("content-type", "").startswith("image/"):
        raise APIError("The RoadGuard API returned a response that is not an image.")
    return response.content
