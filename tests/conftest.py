import pytest
import json

@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    """Give each loader test its own data directory for relative file paths."""
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "data"
    directory.mkdir()
    return directory

@pytest.fixture
def setup_data(data_dir):
    profiles = {
        "user_001": {"known_devices": ["device_001"], "known_countries": ["GB"]},
        "user_002": {"known_devices": ["device_002"], "known_countries": ["FR"]}
        }     

    blocked_ips = {
        "blocked_ips" : ["192.0.2.50"]
    }

    (data_dir / "user_profiles.json").write_text(
                json.dumps(profiles), encoding= "utf-8"
    )

    (data_dir / "blocked_ips.json").write_text(
                json.dumps(blocked_ips), encoding = "utf-8"
    )

    return data_dir