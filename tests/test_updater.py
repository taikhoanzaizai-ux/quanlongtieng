import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import updater


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "installed"
        self.root.mkdir()
        (self.root / "VERSION").write_text("3.1.4")
        (self.root / "data").mkdir()
        (self.root / "data" / "project.json").write_text("project")
        self.stage = Path(temp.name) / "stage"
        self.archive = Path(temp.name) / "update.zip"

    def package(self, extra=None):
        with zipfile.ZipFile(self.archive, "w") as bundle:
            for name in updater.REQUIRED:
                value = "3.1.5" if name == "VERSION" else "MZ code"
                bundle.writestr(name, value)
            if extra:
                bundle.writestr(extra, "unexpected")

    def test_install_preserves_data_and_starts_new_version(self):
        self.package()
        updater.unpack(self.archive, self.stage, "3.1.5")
        launched = []
        updater.install(self.root, self.stage, lambda: launched.append(updater.installed_version(self.root)))
        self.assertEqual(launched, ["3.1.5"])
        self.assertEqual((self.root / "data" / "project.json").read_text(), "project")

    def test_rollback_if_launcher_fails(self):
        self.package()
        updater.unpack(self.archive, self.stage, "3.1.5")

        def fail():
            raise OSError("launch failed")

        with self.assertRaisesRegex(OSError, "launch failed"):
            updater.install(self.root, self.stage, fail)
        self.assertEqual(updater.installed_version(self.root), "3.1.4")
        self.assertFalse((self.root / updater.LAUNCHER).exists())

    def test_reject_unmanaged_and_traversal_paths(self):
        for path in ("../outside", "data/project.json", "dist/../engine/server.py", "dist/CON.js", "dist/index.HTML"):
            with self.subTest(path=path):
                self.package(path)
                with tempfile.TemporaryDirectory() as temporary:
                    with self.assertRaises(ValueError):
                        updater.unpack(self.archive, Path(temporary), "3.1.5")

    def test_version_order(self):
        self.assertGreater(updater.version_key("v3.1.10"), updater.version_key("3.1.9"))
