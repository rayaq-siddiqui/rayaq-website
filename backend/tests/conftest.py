import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest


@pytest.fixture(autouse=True)
def blog_data_dir(tmp_path, monkeypatch):
    directory = tmp_path / "blog-data"
    monkeypatch.setenv("BLOG_DATA_DIR", str(directory))
    return directory
