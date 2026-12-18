"""Read-only release impact hints for a fixed list of upstream repositories."""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request

UPSTREAM = {"openclash": "vernesong/OpenClash", "mihomo": "MetaCubeX/mihomo"}
CHECKS = {
    "dns": (("dns", "nameserver", "fake-ip", "fallback-filter"), r"dns|nameserver|fake[- ]ip"),
    "rules": (("rules", "rule-providers"), r"rule[s]?(?![A-Za-z])|rule[- ]provider"),
    "groups": (("proxy-groups", "proxy-providers"), r"proxy[- ]group|proxy[- ]provider"),
    "config": (("mixed-port", "tun", "listeners"), r"yaml|tunnel|\btun\b|listener|mixed[- ]port"),
}
MAX_BYTES = 1_000_000


def read_json(file):
    content = file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("response exceeds size limit")
    return json.loads(content)


def version(tag):
    match = re.fullmatch(r"[vV]?(\d{1,6})\.(\d{1,6})\.(\d{1,6})(?:\+([0-9A-Za-z.-]{1,60}))?", tag)
    return tuple(int(n) for n in match.groups()[:3]) if match else None


class SameOrigin(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never follow release assets, moved repositories, or arbitrary URLs.
        raise ValueError("unexpected GitHub redirect")


def lookup(name, fixture):
    if fixture:
        with open(fixture, "rb") as file:
            return read_json(file)
    req = urllib.request.Request(
        "https://api.github.com/repos/" + UPSTREAM[name] + "/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "UpdateBento/0.1"},
    )
    with urllib.request.build_opener(SameOrigin()).open(req, timeout=10) as response:
        return read_json(response)


def summarize(name, release, installed, config):
    if not isinstance(release, dict) or release.get("draft") is not False or release.get("prerelease") is not False:
        raise ValueError("release is not declared stable")
    latest = release.get("tag_name")
    if not isinstance(latest, str) or not version(latest):
        raise ValueError("unrecognized stable release tag")
    iv, lv = version(installed), version(latest)
    current = "unknown" if iv is None else "update_available" if iv < lv else "up_to_date" if iv == lv else "ahead"
    notes = release.get("body") or ""
    if not isinstance(notes, str):
        raise ValueError("invalid release notes")
    hints = []
    if current == "update_available":
        for category, (keys, pattern) in CHECKS.items():
            present = None if config is None else [
                key for key in keys if re.search(r"(?m)^[ \t]*['\"]?" + re.escape(key) + r"['\"]?\s*:", config)
            ]
            if re.search(pattern, notes, re.I) and present != []:
                hints.append({"area": category, "present_config_keys": present, "confidence": "keyword_only"})
    return {
        "schema_version": 1,
        "upstream": name,
        "installed": installed,
        "latest": latest,
        "status": current,
        "official_release": "https://github.com/" + UPSTREAM[name] + "/releases/tag/" + latest,
        "review_hints": hints,
        "note": "Keyword matches in the latest release only; no compatibility guarantee or automatic changes.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", choices=UPSTREAM)
    parser.add_argument("--installed", required=True, help="local release tag e.g. v1.19.00")
    parser.add_argument("--config", help="optional local YAML; only key names are inspected")
    parser.add_argument("--fixture", help="offline release JSON, shaped like GitHub Releases API")
    args = parser.parse_args(argv)
    try:
        config = None
        if args.config:
            with open(args.config, "rb") as file:
                content = file.read(MAX_BYTES + 1)
            if len(content) > MAX_BYTES:
                raise ValueError("config exceeds size limit")
            config = content.decode("utf-8")
        result = summarize(args.upstream, lookup(args.upstream, args.fixture), args.installed, config)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        # Do not include release text, config values, or URLs from a proxy.
        if isinstance(exc, urllib.error.HTTPError):
            print(f"UpdateBento: GitHub HTTP {exc.code}; use an offline fixture if unavailable", file=sys.stderr)
        else:
            print("UpdateBento: unable to verify the release or local input", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
