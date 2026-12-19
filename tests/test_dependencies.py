from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from dependencies import missing_pyyaml_message


class DependencySetupTests(unittest.TestCase):
    def test_requirements_pin_pyyaml_major_version(self):
        requirements = (SKILL_ROOT / "requirements.txt").read_text(encoding="utf-8")
        self.assertIn("PyYAML>=6.0,<7", requirements)

    def test_missing_dependency_message_contains_macos_commands(self):
        message = missing_pyyaml_message("Darwin")
        self.assertIn("PyYAML is required", message)
        self.assertIn("python3 -m venv .venv", message)
        self.assertIn("pip install -r requirements.txt", message)
        self.assertIn("pip install PyYAML", message)

    def test_validator_reports_actionable_message_without_pyyaml(self):
        process = subprocess.run(
            [sys.executable, "-S", str(SCRIPTS / "run_e2e_sanity.py"), "validate"],
            cwd=SKILL_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, 2)
        self.assertIn("PyYAML is required", process.stderr)
        self.assertIn("pip install -r requirements.txt", process.stderr)

    def test_missing_dependency_message_contains_windows_commands(self):
        message = missing_pyyaml_message("Windows")
        self.assertIn("Windows setup", message)
        self.assertIn("py -3 -m venv .venv", message)
        self.assertIn(".venv\\Scripts\\python.exe -m pip install -r requirements.txt", message)


class ValidatorConfigSourceTests(unittest.TestCase):
    def test_validator_config_is_loaded_from_openai_yaml(self):
        source = (SCRIPTS / "run_e2e_sanity.py").read_text(encoding="utf-8")
        self.assertIn("cfg = load_validator_config()", source)
        self.assertIn("OPENAI_YAML.read_text", source)
        self.assertNotIn("SKILL_CONFIG", source)


if __name__ == "__main__":
    unittest.main()
