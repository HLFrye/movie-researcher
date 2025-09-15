import toml
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'config.toml')

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Config file not found at {CONFIG_PATH}")
    return toml.load(CONFIG_PATH)
