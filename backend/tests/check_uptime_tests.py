import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "tools" / "check_uptime.sh"


@pytest.fixture
def run_check(tmp_path):
    def run(curl_fails, open_issue=""):
        calls = tmp_path / "calls"
        calls.write_text("")
        (tmp_path / "tries").write_text("")
        # curl fails its first `curl_fails` calls, then succeeds.
        (tmp_path / "curl").write_text(
            f'#!/bin/bash\necho x >> {tmp_path}/tries\n'
            f'[ "$(wc -l < {tmp_path}/tries)" -gt {curl_fails} ] || {{ echo "curl: (22) 502" >&2; exit 22; }}\n'
        )
        (tmp_path / "gh").write_text(
            f'#!/bin/bash\necho "$1 $2 $3" >> {calls}\n[ "$2" = list ] && echo "{open_issue}"\nexit 0\n'
        )
        for name in ("curl", "gh"):
            (tmp_path / name).chmod(0o755)
        env = {"PATH": f"{tmp_path}:{os.environ['PATH']}", "UPTIME_ATTEMPTS": "3", "UPTIME_WAIT": "0"}
        subprocess.run([str(SCRIPT)], env=env, check=True, capture_output=True, timeout=30)
        return calls.read_text()

    return run


def test_healthy_site_opens_nothing(run_check):
    assert run_check(curl_fails=0) == "issue list --state\n"


def test_a_short_blip_is_not_an_outage(run_check):
    assert run_check(curl_fails=2) == "issue list --state\n"


def test_an_outage_opens_one_issue(run_check):
    assert "issue create" in run_check(curl_fails=3)


def test_a_continuing_outage_does_not_open_another(run_check):
    assert "issue create" not in run_check(curl_fails=3, open_issue="7")


def test_recovery_closes_the_issue(run_check):
    assert "issue close 7" in run_check(curl_fails=0, open_issue="7")
