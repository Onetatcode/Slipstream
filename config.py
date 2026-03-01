import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

CONFIG_FILE = Path("settings.json")

DEFAULT_CONFIG: Dict[str, Any] = {
    "power_level": 50,
    "max_load": 5.75, 
    "cool_down_target": 3.45,
    "export_path": "./exports",
    "export_format": "sqlite",  # Setting up for our data pipeline!
    "target_network": "192.168.1.0/24", # Swapped to a safe local subnet default
    "scan_speed": 300 
}

def calculate_thermal_limits(power_level: int) -> tuple[float, float]:
    """Dynamically calculates max system load based on power level (10-100%)."""
    # Math: 100% power = ~11.5 max load. 50% = 5.75 max load.
    max_load = (power_level / 100.0) * 11.5 
    cool_down = max_load * 0.6  # Cool down to 60% of max load before resuming
    return round(max_load, 2), round(cool_down, 2)

def load_config() -> Dict[str, Any]:
    """Load configuration from JSON, creating default if missing."""
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        config = DEFAULT_CONFIG
    else:
        try:
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
                # Merge with defaults for missing keys (future-proofing)
                for k, v in DEFAULT_CONFIG.items():
                    if k not in config:
                        config[k] = v
        except Exception:
            config = DEFAULT_CONFIG
    
    # Ensure the export directory actually exists so we don't crash on save
    os.makedirs(config.get("export_path", "./exports"), exist_ok=True)
    return config

def save_config(config: Dict[str, Any]):
    """Persist configuration to JSON file, auto-calculating thermal limits."""
    # Automatically recalculate loads if power_level is updated
    if "power_level" in config:
        max_l, cool_l = calculate_thermal_limits(config["power_level"])
        config["max_load"] = max_l
        config["cool_down_target"] = cool_l

    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

def get_setting(key: str) -> Optional[Any]:
    """Retrieve a single setting value."""
    return load_config().get(key, DEFAULT_CONFIG.get(key))