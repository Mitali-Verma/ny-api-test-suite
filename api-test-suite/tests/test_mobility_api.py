"""
Mobility API Test Suite
=======================
Contract, schema, and reliability tests for real-world mobility-domain APIs.
Inspired by the Namma Yatri open-mobility platform architecture.

Author: Mitali Verma
"""

import pytest
import requests
import time

# ─── Constants ────────────────────────────────────────────────────────────────

OPEN_METEO_BASE = "https://api.open-meteo.com/v1"
NAMMA_YATRI_SITE = "https://nammayatri.in"
TIMEOUT = 10  # seconds


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def bengaluru_forecast():
    """Fetch a single forecast response for Bengaluru — reused across tests."""
    params = {
        "latitude": 12.9716,
        "longitude": 77.5946,
        "current": "temperature_2m,wind_speed_10m",
        "hourly": "temperature_2m,precipitation_probability",
        "forecast_days": 1,
    }
    response = requests.get(f"{OPEN_METEO_BASE}/forecast", params=params, timeout=TIMEOUT)
    return response


@pytest.fixture(scope="session")
def multi_city_responses():
    """Fetch forecasts for cities where Namma Yatri operates — batch fixture."""
    cities = {
        "bengaluru": (12.9716, 77.5946),
        "chennai":   (13.0827, 80.2707),
        "kolkata":   (22.5726, 88.3639),
        "delhi":     (28.6139, 77.2090),
    }
    results = {}
    for city, (lat, lng) in cities.items():
        resp = requests.get(
            f"{OPEN_METEO_BASE}/forecast",
            params={"latitude": lat, "longitude": lng, "current": "temperature_2m"},
            timeout=TIMEOUT,
        )
        results[city] = resp
    return results


# ─── 1. Availability Tests ─────────────────────────────────────────────────────

class TestAPIAvailability:
    """Verify core endpoints are reachable and responsive."""

    def test_namma_yatri_site_is_up(self):
        """Namma Yatri public site should return 200."""
        resp = requests.get(NAMMA_YATRI_SITE, timeout=TIMEOUT)
        assert resp.status_code == 200, f"Site down: got {resp.status_code}"

    def test_open_meteo_forecast_endpoint_reachable(self, bengaluru_forecast):
        """Forecast API should return 200 for valid coordinates."""
        assert bengaluru_forecast.status_code == 200

    def test_response_time_under_3_seconds(self):
        """API must respond within 3s — critical for ride-hailing SLAs."""
        start = time.time()
        requests.get(
            f"{OPEN_METEO_BASE}/forecast",
            params={"latitude": 12.97, "longitude": 77.59, "current": "temperature_2m"},
            timeout=TIMEOUT,
        )
        elapsed = time.time() - start
        assert elapsed < 3.0, f"Too slow: {elapsed:.2f}s (SLA: 3s)"


# ─── 2. Schema / Contract Tests ────────────────────────────────────────────────

class TestResponseSchema:
    """Validate that API responses conform to their documented contracts."""

    def test_response_is_valid_json(self, bengaluru_forecast):
        """Response body must be parseable as JSON."""
        data = bengaluru_forecast.json()
        assert isinstance(data, dict)

    def test_top_level_schema_keys_present(self, bengaluru_forecast):
        """All documented top-level keys must exist in response."""
        data = bengaluru_forecast.json()
        required_keys = {"latitude", "longitude", "timezone", "current", "hourly"}
        missing = required_keys - data.keys()
        assert not missing, f"Missing schema keys: {missing}"

    def test_current_block_has_temperature(self, bengaluru_forecast):
        """Current weather block must include temperature_2m."""
        current = bengaluru_forecast.json()["current"]
        assert "temperature_2m" in current, "temperature_2m missing from current block"

    def test_hourly_block_has_required_fields(self, bengaluru_forecast):
        """Hourly block must contain time, temperature, and precipitation arrays."""
        hourly = bengaluru_forecast.json()["hourly"]
        for field in ["time", "temperature_2m", "precipitation_probability"]:
            assert field in hourly, f"Missing hourly field: {field}"

    def test_hourly_arrays_have_equal_length(self, bengaluru_forecast):
        """All hourly arrays must be the same length — mismatches cause index errors."""
        hourly = bengaluru_forecast.json()["hourly"]
        lengths = {k: len(v) for k, v in hourly.items()}
        unique_lengths = set(lengths.values())
        assert len(unique_lengths) == 1, f"Hourly array length mismatch: {lengths}"


# ─── 3. Data Integrity Tests ───────────────────────────────────────────────────

class TestDataIntegrity:
    """Validate that returned values are within physically meaningful bounds."""

    def test_temperature_is_realistic(self, bengaluru_forecast):
        """Bengaluru temperature should be between 10°C and 50°C."""
        temp = bengaluru_forecast.json()["current"]["temperature_2m"]
        assert 10 <= temp <= 50, f"Unrealistic temperature: {temp}°C"

    def test_coordinates_echo_back_correctly(self, bengaluru_forecast):
        """API must return coordinates close to what was requested."""
        data = bengaluru_forecast.json()
        assert abs(data["latitude"] - 12.9716) < 1.0
        assert abs(data["longitude"] - 77.5946) < 1.0

    def test_precipitation_probability_within_bounds(self, bengaluru_forecast):
        """Precipitation probability must be 0–100 for every hour."""
        probs = bengaluru_forecast.json()["hourly"]["precipitation_probability"]
        for i, p in enumerate(probs):
            assert 0 <= p <= 100, f"Out-of-bounds probability at hour {i}: {p}"

    def test_timezone_is_string(self, bengaluru_forecast):
        """Timezone field must be a non-empty string."""
        tz = bengaluru_forecast.json()["timezone"]
        assert isinstance(tz, str) and len(tz) > 0


# ─── 4. Multi-City / Regression Tests ─────────────────────────────────────────

class TestMultiCityCoverage:
    """
    Simulate multi-city regression testing — mirrors how Namma Yatri
    must ensure quality across Bengaluru, Chennai, Kolkata, and Delhi.
    """

    @pytest.mark.parametrize("city", ["bengaluru", "chennai", "kolkata", "delhi"])
    def test_all_cities_return_200(self, multi_city_responses, city):
        assert multi_city_responses[city].status_code == 200, \
            f"API failed for city: {city}"

    @pytest.mark.parametrize("city", ["bengaluru", "chennai", "kolkata", "delhi"])
    def test_all_cities_have_temperature(self, multi_city_responses, city):
        data = multi_city_responses[city].json()
        assert "temperature_2m" in data["current"], \
            f"Missing temperature for city: {city}"

    def test_cities_return_different_temperatures(self, multi_city_responses):
        """Sanity check: different cities shouldn't return identical temperatures."""
        temps = [
            r.json()["current"]["temperature_2m"]
            for r in multi_city_responses.values()
        ]
        assert len(set(temps)) > 1, "All cities returned identical temperatures — suspicious"


# ─── 5. Negative / Edge-Case Tests ────────────────────────────────────────────

class TestNegativeCases:
    """Test how the API handles invalid or boundary inputs."""

    def test_invalid_coordinates_returns_error(self):
        """Coordinates beyond valid range (lat>90) should return a client error."""
        resp = requests.get(
            f"{OPEN_METEO_BASE}/forecast",
            params={"latitude": 999, "longitude": 999, "current": "temperature_2m"},
            timeout=TIMEOUT,
        )
        assert resp.status_code in {400, 422}, \
            f"Expected 4xx for invalid coords, got {resp.status_code}"

    def test_missing_required_param_returns_error(self):
        """Omitting latitude should fail gracefully — not 500."""
        resp = requests.get(
            f"{OPEN_METEO_BASE}/forecast",
            params={"longitude": 77.5946, "current": "temperature_2m"},
            timeout=TIMEOUT,
        )
        assert resp.status_code in {400, 422}

    def test_error_response_has_reason_field(self):
        """Error responses should include a human-readable reason — aids debugging."""
        resp = requests.get(
            f"{OPEN_METEO_BASE}/forecast",
            params={"latitude": 999, "longitude": 999, "current": "temperature_2m"},
            timeout=TIMEOUT,
        )
        data = resp.json()
        assert "reason" in data or "error" in data, \
            "Error response missing reason/error field — bad DX for debugging"
