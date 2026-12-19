"""Runtime dependency checks shared by the skill's maintenance scripts."""
from __future__ import annotations

import platform


class DependencyError(RuntimeError):
    """Raised when a required maintenance dependency is unavailable."""


def missing_pyyaml_message(platform_name: str | None = None) -> str:
    """Return an actionable local-validation setup message for the host OS."""
    platform_name = platform_name or platform.system()
    if platform_name == "Windows":
        return (
            "PyYAML is required for local resource validation, but it is not installed.\n"
            "Windows setup (PowerShell, from the skill root):\n"
            "  py -3 -m venv .venv\n"
            "  .\\.venv\\Scripts\\python.exe -m pip install --upgrade pip\n"
            "  .\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n"
            "If a virtual environment is already active, run:\n"
            "  python -m pip install PyYAML\n"
            "Then rerun the command."
        )
    return (
        "PyYAML is required for local resource validation, but it is not installed.\n"
        f"{platform_name} setup (from the skill root):\n"
        "  python3 -m venv .venv\n"
        "  .venv/bin/python -m pip install --upgrade pip\n"
        "  .venv/bin/python -m pip install -r requirements.txt\n"
        "If a virtual environment is already active, run:\n"
        "  python3 -m pip install PyYAML\n"
        "Then rerun the command."
    )


def require_pyyaml():
    """Import and return PyYAML, raising an actionable error when absent."""
    try:
        import yaml
    except ImportError as exc:
        raise DependencyError(missing_pyyaml_message()) from exc
    return yaml
