import yaml
from pdf_tools.config import load_config, GLOBAL_CONFIG_PATH, PROJECT_LOCAL_CONFIG

# This verifies: - Default config loads, - Global config overrides defaults, - Project-local config overrides global


def test_default_config_loaded(clean_home, monkeypatch):
    # Act
    cfg = load_config()

    # Assert
    assert "logging" in cfg
    assert "log_file" in cfg["logging"]


def test_global_config_overrides_default(clean_home, monkeypatch):
    # Arrange
    global_cfg = {
        "logging": {
            "level": "DEBUG"
        }
    }
    with open(GLOBAL_CONFIG_PATH, "w") as f:
        yaml.dump(global_cfg, f)

    # Act
    cfg = load_config()

    # Assert
    assert cfg["logging"]["level"] == "DEBUG"


def test_project_local_overrides_global(clean_home, monkeypatch):
    # Arrange
    # Global config
    with open(GLOBAL_CONFIG_PATH, "w") as f:
        yaml.dump({"logging": {"level": "INFO"}}, f)

    # Project-local config
    with open(PROJECT_LOCAL_CONFIG, "w") as f:
        yaml.dump({"logging": {"level": "WARNING"}}, f)

    # Act
    cfg = load_config()

    # Assert
    assert cfg["logging"]["level"] == "WARNING"