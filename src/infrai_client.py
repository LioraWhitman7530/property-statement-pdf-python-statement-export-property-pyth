"""Small HTTP boundary for the two Infrai operations used by the example."""

from __future__ import annotations

import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"Infrai request rejected ({code})")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, key: str | None = None, base_url="https://api.infrai.cc/v1", session: Any = None) -> None:
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")
        self.session = session or requests.Session()

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for attempt in range(3):
            url = f"{self.base_url[:-3]}{path}" if self.base_url.endswith("/v1") else f"{self.base_url}{path}"
            response = self.session.request(method=method, url=url, json=body, headers=headers)
            envelope = response.json()
            if not envelope.get("ok"):
                if response.status_code == 429 and attempt < 2:
                    retry_after = response.headers.get("Retry-After")
                    time.sleep(float(retry_after) if retry_after else 2**attempt)
                    continue
                if response.status_code >= 500 and attempt < 2:
                    time.sleep(2**attempt)
                    continue
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, response.status_code)
            if response.status_code < 500:
                return envelope
            if attempt == 2:
                raise InfraiError("SERVER_RESPONSE", envelope.get("error"), response.status_code)
            time.sleep(2**attempt)
        raise InfraiError("REQUEST_REJECTED", {}, 0)

    def generate_pdf(self, markdown: str, store: bool = False) -> dict[str, Any]:
        body = {"markdown": markdown, "page_size": "A4", "orientation": "portrait", "store": store}
        return self._request("POST", "/v1/pdf/generate", body)

    def usage_timeseries(self) -> dict[str, Any]:
        return self._request("GET", "/v1/account/usage/timeseries")
