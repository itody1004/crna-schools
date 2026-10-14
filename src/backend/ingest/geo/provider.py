from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class GeocodePoint:
    latitude: float
    longitude: float


class NominatimGeocoder:
    def __init__(self) -> None:
        self.base_url = os.getenv("CRNA_GEOCODER_NOMINATIM_URL", "https://nominatim.openstreetmap.org/search")
        self.user_agent = os.getenv(
            "CRNA_GEOCODER_USER_AGENT",
            "crna-schools-internal/0.1 (+https://www.coacrna.org/)",
        )
        self.request_delay_sec = float(os.getenv("CRNA_GEOCODER_REQUEST_DELAY_SEC", "1.1"))
        self.timeout_sec = float(os.getenv("CRNA_GEOCODER_TIMEOUT_SEC", "20"))
        self._last_request_at = 0.0

    def _throttle(self) -> None:
        now = time.monotonic()
        wait_for = self.request_delay_sec - (now - self._last_request_at)
        if wait_for > 0:
            time.sleep(wait_for)
        self._last_request_at = time.monotonic()

    def geocode(self, query: str) -> GeocodePoint | None:
        query = " ".join(query.split())
        if not query:
            return None

        self._throttle()
        params = urllib.parse.urlencode(
            {
                "q": query,
                "format": "jsonv2",
                "addressdetails": "0",
                "limit": "1",
            }
        )
        req = urllib.request.Request(
            f"{self.base_url}?{params}",
            headers={
                "User-Agent": self.user_agent,
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=self.timeout_sec) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
        if not payload:
            return None
        first = payload[0]
        return GeocodePoint(latitude=float(first["lat"]), longitude=float(first["lon"]))
