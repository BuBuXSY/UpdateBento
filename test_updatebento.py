import json
import subprocess
import sys
import tempfile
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

    def test_baseline_change_detection_and_input_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            prior = tmp / "prior.json"
            original = run("mihomo", "--installed", "v1.19.20", "--fixture", "examples/release.json").stdout
            prior.write_text(original, encoding="utf-8")
            same = run("mihomo", "--installed", "v1.19.20", "--fixture", "examples/release.json",
                       "--baseline", str(prior))
            self.assertEqual(same.returncode, 0, same.stderr)
            self.assertFalse(json.loads(same.stdout)["comparison"]["changed"])
            fixture = tmp / "new-release.json"
            fixture.write_text(json.dumps(dict(tag_name="v1.19.36", draft=False, prerelease=False,
                                              body="DNS only")), encoding="utf-8")
            changed = run("mihomo", "--installed", "v1.19.20", "--fixture", str(fixture),
                          "--config", "examples/mihomo.yaml", "--baseline", str(prior))
            self.assertEqual(changed.returncode, 0, changed.stderr)
            diff = json.loads(changed.stdout)["comparison"]
            self.assertTrue(diff["newer_release"])
            self.assertEqual(diff["review_areas_removed"], ["config", "rules"])
            self.assertEqual(diff["review_key_matches_changed"], ["dns"])
            self.assertEqual(prior.read_text(encoding="utf-8"), original)

    def test_baseline_rejects_incompatible_and_untrusted_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            baseline = Path(tmp) / "baseline.json"
            valid = json.loads(run("mihomo", "--installed", "v1.19.20",
                                   "--fixture", "examples/release.json").stdout)
            variants = [dict(valid, upstream="openclash"), dict(valid, schema_version=True),
                        dict(valid, review_hints=[{"area": "dns", "present_config_keys": ["secret-value"]}])]
            for variant in variants:
                baseline.write_text(json.dumps(variant), encoding="utf-8")
                r = run("mihomo", "--installed", "v1.19.20", "--fixture", "examples/release.json",
                        "--baseline", str(baseline))
                self.assertEqual(r.returncode, 1)
                self.assertEqual(r.stdout, "")
                self.assertNotIn("secret-value", r.stderr)

    def test_bad_fixture_is_error(self):
        self.assertEqual(run("mihomo", "--installed", "v1.19.0", "--fixture", __file__).returncode, 1)

    def test_upstream_allowlist(self):
        self.assertEqual(run("other/name", "--installed", "v1.19.0").returncode, 2)


if __name__ == "__main__":
    unittest.main()
