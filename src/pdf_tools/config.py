import os
import yaml
from importlib import resources

GLOBAL_CONFIG_PATH = os.path.expanduser("~/.pdfscan/config.yaml")
PROJECT_LOCAL_CONFIG = "pdfscan.yaml"


def load_yaml_if_exists(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            return yaml.safe_load(f) or {}
    return {}


def load_default_config():
    """Load default_config.yaml bundled with the package."""
    with resources.open_text("pdf_tools", "default_config.yaml") as f:
        return yaml.safe_load(f)


def ensure_global_config_exists(default_config):
    """Create ~/.pdfscan/config.yaml if missing."""
    folder = os.path.dirname(GLOBAL_CONFIG_PATH)
    os.makedirs(folder, exist_ok=True)

    if not os.path.exists(GLOBAL_CONFIG_PATH):
        with open(GLOBAL_CONFIG_PATH, "w") as f:
            yaml.dump(default_config, f)


def merge_configs(base, override):
    """Deep merge override into base."""
    merged = base.copy()
    for key, value in override.items():
        if isinstance(value, dict) and key in merged:
            merged[key] = merge_configs(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config():
    """Load default + global override + project-local config."""
    default_cfg = load_default_config()

    ensure_global_config_exists(default_cfg)
    global_cfg = load_yaml_if_exists(GLOBAL_CONFIG_PATH)

    project_cfg = load_yaml_if_exists(PROJECT_LOCAL_CONFIG)

    # Merge in correct order
    cfg = merge_configs(default_cfg, global_cfg)
    cfg = merge_configs(cfg, project_cfg)

    return cfg
