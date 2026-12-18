import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*args):
    return subprocess.run([sys.executable, str(HERE / "updatebento.py"), *args],
                          cwd=HERE, text=True, capture_output=True, check=False)


class UpdateCLI(unittest.TestCase):
    def test_matching_local_areas_without_config_values(self):
        r = run("mihomo", "--installed", "v1.19.02", "--fixture", "examples/release.json",
                "--config", "examples/mihomo.yaml")
        self.assertEqual(r.returncode, 0, r.stderr)
        o = json.loads(r.stdout)
        self.assertEqual(o["status"], "update_available")
        self.assertEqual([h["area"] for h in o["review_hints"]], ["dns", "rules"])
        self.assertNotIn("192.0.2.53", r.stdout)

    def test_numeric_order_and_ahead(self):
        for tag, expected in (("v1.19.09", "update_available"), ("v1.19.35", "up_to_date"),
                              ("v1.20.0", "ahead"), ("snapshot", "unknown")):
            with self.subTest(tag=tag):
                r = run("mihomo", "--installed", tag, "--fixture", "examples/release.json")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout)["status"], expected)

    def test_bad_fixture_is_error(self):
        self.assertEqual(run("mihomo", "--installed", "v1.19.0", "--fixture", __file__).returncode, 1)

    def test_upstream_allowlist(self):
        self.assertEqual(run("other/name", "--installed", "v1.19.0").returncode, 2)


if __name__ == "__main__":
    unittest.main()
