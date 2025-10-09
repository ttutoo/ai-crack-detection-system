import os
from typing import Any, Dict
import yaml
from pathlib import Path

class Config:
    """Configuration manager using YAML files."""

    _instance = None
    _config = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        """Load configuration from YAML file."""
        config_path = Path(__file__).parent / "config.yaml"

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, 'r', encoding='utf-8') as file:
            self._config = yaml.safe_load(file)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'app.name', 'model.path')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config

        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def get_nested(self, *keys: str) -> Any:
        """
        Get nested configuration value.

        Args:
            *keys: Configuration keys in order

        Returns:
            Configuration value
        """
        value = self._config
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return None

    def all(self) -> Dict[str, Any]:
        """Get all configuration as dictionary."""
        return self._config.copy() if self._config else {}

    def reload(self):
        """Reload configuration from file."""
        self._load_config()


# Global configuration instance
config = Config()