import pytest

@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    """Give each loader test its own data directory for relative file paths."""
    monkeypatch.chdir(tmp_path)
    directory = tmp_path / "data"
    directory.mkdir()
    return directory