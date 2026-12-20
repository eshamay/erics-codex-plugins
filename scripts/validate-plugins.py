"""Check the repository's local marketplace and portable skill packages."""

import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ROOT / "plugins"
CATALOG = ROOT / ".agents/plugins/marketplace.json"
VERSION = r"(?:0|[1-9][0-9]*)"
IDENTIFIERS = r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_path(path, boundary):
    target = path.resolve(strict=True)
    require(boundary in target.parents, f"{path} resolves outside {boundary}")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def read_object(path):
    require(path.is_file(), f"Expected a regular file at {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error
    require(isinstance(data, dict), f"{path} must contain a JSON object")
    return data


def nonempty(value):
    return isinstance(value, str) and value.strip()


def valid_version(version):
    pattern = rf"{VERSION}\.{VERSION}\.{VERSION}(?:-({IDENTIFIERS}))?(?:\+{IDENTIFIERS})?"
    match = nonempty(version) and re.fullmatch(pattern, version)
    if not match:
        return False
    # Only numeric prerelease identifiers forbid leading zeros. Build metadata allows them.
    prerelease = match.group(1) or ""
    return not any(re.fullmatch(r"0[0-9]+", part) for part in prerelease.split("."))


def check_package(package):
    # Check links before reading the manifest, skill files or bundled references.
    for path in package.rglob("*"):
        if path.is_symlink():
            check_path(path, package)

    path = package / "plugin.json"
    require(not (package / ".codex-plugin/plugin.json").exists(),
            f"{package}: use a single portable plugin.json")
    manifest = read_object(path)
    require(manifest.get("name") == package.name, f"{path}: name must be {package.name}")
    require(nonempty(manifest.get("description")), f"{path}: missing description")
    require(valid_version(manifest.get("version")),
            f"{path}: expected a version such as 0.1.0")
    require("skills" not in manifest, f"{path}: portable plugins discover skills/ automatically")

    skills = package / "skills"
    entries = [p / "SKILL.md" for p in skills.iterdir() if p.is_dir()]
    require(entries, f"{skills}: expected at least one <skill-name>/SKILL.md")
    for entry in entries:
        require(entry.is_file() and entry.read_text(encoding="utf-8").strip(),
                f"Missing or empty skill entry point at {entry}")


def validate():
    check_path(CATALOG, ROOT)
    catalog = read_object(CATALOG)
    require(catalog.get("name") == "erics-codex-plugins", f"{CATALOG}: wrong marketplace name")
    interface = catalog.get("interface")
    require(isinstance(interface, dict) and nonempty(interface.get("displayName")),
            f"{CATALOG}: expected interface.displayName")
    plugins = catalog.get("plugins")
    require(isinstance(plugins, list) and plugins, f"{CATALOG}: expected a nonempty plugins array")

    require(PLUGINS.resolve(strict=True) == PLUGINS, f"{PLUGINS} must be a real directory")
    packages = {p.name for p in PLUGINS.iterdir() if p.is_dir() or p.is_symlink()}
    seen = set()
    for index, plugin in enumerate(plugins):
        label = f"{CATALOG}: plugins[{index}]"
        require(isinstance(plugin, dict), f"{label} must be an object")
        name = plugin.get("name")
        require(nonempty(name) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name),
                f"{label}: expected a kebab-case name")
        require(name not in seen, f"{label}: duplicate plugin {name}")
        seen.add(name)
        expected = f"./plugins/{name}"
        source = plugin.get("source")
        require(isinstance(source, dict) and source.get("source") == "local"
                and source.get("path") == expected, f"{label}: expected local source {expected}")
        policy = plugin.get("policy")
        require(isinstance(policy, dict) and policy.get("installation") == "AVAILABLE"
                and policy.get("authentication") == "ON_INSTALL",
                f"{label}: expected AVAILABLE installation and ON_INSTALL authentication")
        require(nonempty(plugin.get("category")), f"{label}: missing category")
        package = PLUGINS / name
        require(name in packages and not package.is_symlink(),
                f"{label}: expected a real package directory at {package}")
        check_package(package)

    require(packages == seen, f"Unlisted packages in plugins/: {sorted(packages - seen)}")
    print(f"Validated {len(seen)} plugin(s) in {catalog['name']}")


if __name__ == "__main__":
    try:
        validate()
    except (OSError, RuntimeError, ValueError) as error:
        sys.exit(f"Validation failed: {error}")
