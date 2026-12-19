#!/usr/bin/env python3
"""Render policy translations and check that required sections were not omitted."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LOCALES = {"en", "fr", "de", "es", "it", "pt-BR", "ja", "ko", "zh-Hans", "zh-Hant"}
LINKS = [
    ("Google Privacy", "https://policies.google.com/privacy"),
    ("Google Partners", "https://policies.google.com/technologies/partner-sites"),
    ("Google International Transfers", "https://policies.google.com/privacy/frameworks"),
    ("CNIL", "https://www.cnil.fr/"),
]


def render_all(check=False):
    data = json.loads((ROOT / "policies.json").read_text(encoding="utf-8"))
    assert set(data["locales"]) == LOCALES, "Missing or unexpected locale"
    assert len(data["sectionOrder"]) == len(set(data["sectionOrder"])) == 10
    for locale, policy in data["locales"].items():
        assert set(policy["sections"]) == set(data["sectionOrder"]), locale
        assert all(isinstance(s, str) and s.strip() for s in (
            policy["title"], policy["updated"], policy["contactLabel"], policy["linksLabel"]
        )), locale
        sections = policy["sections"]
        assert "12" in sections["retention"][1] and "24" in sections["retention"][1], locale
        assert all(name in sections["scope"][1] for name in (
            "ChromArcade", "ColorFocus", "ColorBlend", "ColorSweep", "ColorLink", "ColorRise"
        )), locale
        assert "ColorRise" in sections["local"][1], locale
        assert all(name in sections["ads"][1] for name in (
            "AdMob", "User Messaging Platform", "Privacy choices"
        )), locale
        parts = [policy["title"], policy["updated"],
                 f'{policy["contactLabel"]}: {data["contact"]}']
        for number, key in enumerate(data["sectionOrder"], start=1):
            heading, body = sections[key]
            assert heading.strip() and body.strip(), (locale, key)
            assert set(re.findall(r"{{(.*?)}}", body)) <= {"operator", "contact"}, (locale, key)
            body = body.replace("{{operator}}", data["operator"]).replace("{{contact}}", data["contact"])
            parts.append(f"{number}. {heading}\n\n{body}")
        parts.append(policy["linksLabel"] + "\n\n" + "\n".join(f"{name}: {url}" for name, url in LINKS))
        content = "\n\n".join(parts) + "\n"
        assert "{{" not in content and "}}" not in content, locale
        assert data["operator"] in content and data["contact"] in content, locale
        assert "\ufffd" not in content, locale
        target = ROOT / f"PrivacyPolicy.{locale}.txt"
        if check:
            assert target.read_text(encoding="utf-8") == content, f"Stale output: {target.name}"
        else:
            target.write_text(content, encoding="utf-8")
    print(f'{"Checked" if check else "Rendered"} {len(LOCALES)} complete policies; section, placeholder, contact, and retention checks passed.')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check existing output without modifying files")
    render_all(parser.parse_args().check)
