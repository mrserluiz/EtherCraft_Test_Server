import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import quarantine as q


class QuarantineTest(unittest.TestCase):
    def test_attribution(self):
        fatal = "Encountered an unexpected exception\n"
        active = {"A", "B", "FAWE"}
        self.assertIsNone(q.suspect("Disabling A.jar", active))
        self.assertIsNone(q.suspect(fatal + "A.jar B.jar", active))
        self.assertIsNone(q.suspect(fatal + "OutOfMemoryError A.jar", active))
        self.assertEqual(q.suspect("B.jar\n" + fatal + "A.jar", active), "A")
        self.assertEqual(q.suspect(fatal + "com.sk89q.worldedit.extension.platform.NoCapablePlatformException", active), "FAWE")

    def test_cycle(self):
        self.assertEqual(q.closure({"A"}, {"A": {"B"}, "B": {"A", "C"}}), {"A","B","C"})

    def test_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = Path(tmp) / "A.jar"
            with ZipFile(jar, "w") as z:
                z.writestr("paper-plugin.yml", "dependencies:\n  server:\n    B: {}\n    C: {required: false}")
            self.assertEqual(q.dependencies(jar), ({"B"}, set()))

    def test_list_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = Path(tmp) / "A.jar"
            with ZipFile(jar, "w") as z:
                z.writestr("paper-plugin.yml", "dependencies: [Support, {name: Vault, required: false}, {name: Base, required: true}]")
            self.assertEqual(q.dependencies(jar), ({"Support", "Base"}, set()))

    def test_sequence(self):
        seen = []
        def download(folder, label, *args):
            with ZipFile(folder / (label + ".jar"), "w") as z:
                deps = {"A": ["Support"], "Child": ["A"]}.get(label, [])
                z.writestr("plugin.yml", f"name: {label}\ndepend: {deps}")
        def run(server, report, log, names, cross):
            seen.append(set(names))
            if "A" in names:
                log.write_text("Encountered an unexpected exception\nA.jar")
                raise RuntimeError("crash")
        catalog = {"A", "Child", "Support", "Healthy"}
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(
            q, CATALOG=catalog, OUT=Path(tmp), REPORT=Path(tmp)/"log"
        ), patch.object(q.m, "select", return_value=None), patch.multiple(
            q.f, paper=lambda root,*a: (root/"paper.jar").touch(),
            modrinth=download, run=run, note=lambda *a: None
        ), patch.dict(q.os.environ, FOCUS="", GITHUB_EVENT_NAME="test"):
            self.assertEqual(q.main(), 1)
            self.assertEqual(seen, [catalog, {"Healthy", "Support"}, {"A", "Support"}])
            seen.clear()
            q.os.environ["FOCUS"] = "A"
            self.assertEqual(q.main(), 1)
            self.assertEqual(seen, [{"A", "Support"}])


if __name__ == "__main__":
    unittest.main()
