import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gameboost.game_config import SETTINGS, apply_balanced_settings, boost_config

class ConfigTests(unittest.TestCase):
    def test_adds_section_without_changing_existing_text(self):
        result = apply_balanced_settings("[/Script/Engine.RendererSettings]\nr.Test=1\n")
        self.assertIn("r.Test=1", result)
        self.assertIn("[SystemSettings]", result)
        for key, value in SETTINGS.items():
            self.assertIn(f"{key}={value}", result)

    def test_replaces_existing_values_and_preserves_other_section(self):
        source = "[SystemSettings]\nr.ShadowQuality=5\nr.Custom=1\n[Other]\nr.Keep=2\n"
        result = apply_balanced_settings(source)
        self.assertIn("r.ShadowQuality=2", result)
        self.assertNotIn("r.ShadowQuality=5", result)
        self.assertIn("r.Custom=1", result)
        self.assertIn("[Other]\nr.Keep=2", result)

    def test_is_idempotent(self):
        first = apply_balanced_settings("[SystemSettings]\nr.Custom=1\n")
        self.assertEqual(apply_balanced_settings(first), first)

    def test_backup_preserves_original_before_edit(self):
        with TemporaryDirectory() as folder:
            config = Path(folder) / "Engine.ini"
            original = "[SystemSettings]\nr.ShadowQuality=5\n"
            config.write_text(original, encoding="utf-8")
            backup = boost_config(config)
            self.assertEqual(backup.read_text(encoding="utf-8"), original)
            self.assertIn("r.ShadowQuality=2", config.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
