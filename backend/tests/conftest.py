import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

import weather


@pytest.fixture(autouse=True)
def blog_data_dir(tmp_path, monkeypatch):
    directory = tmp_path / "blog-data"
    monkeypatch.setenv("BLOG_DATA_DIR", str(directory))
    return directory


@pytest.fixture(autouse=True)
def weather_stays_offline(monkeypatch):
    def no_network(*_args, **_kwargs):
        raise AssertionError("a test tried to reach Open-Meteo")

    monkeypatch.setattr(weather.requests, "get", no_network)
    monkeypatch.setattr(weather, "start_refresh", lambda: None)
    monkeypatch.setattr(weather, "_cached", (None, {}))
    monkeypatch.setattr(weather, "_last_attempt_here", -math.inf)
