"""Refresh the two curated entries from their latest stable GitHub Releases."""
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen
import zipfile


def stable(version):
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version):
        raise ValueError(f"Expected stable release version, got {version!r}")
    return tuple(map(int, version.split(".")))


def update(plugin, repo, source, release, download):
    tag = release["tag_name"]
    version = tag.removeprefix("v")
    if tag != "v" + version or release["draft"] or release["prerelease"]:
        raise ValueError(f"Not a public stable tag: {tag}")
    if stable(version) < stable(source["version"]):
        raise ValueError(f"Refusing to downgrade {plugin}")
    name = f"{plugin}-{version}.frplugin"
    url = f"https://github.com/Leafuke/{repo}/releases/download/{tag}/{name}"
    assets = {a["browser_download_url"] for a in release["assets"]}
    if not {url, url + ".sha256"} <= assets:
        raise ValueError(f"Missing release assets for {plugin}")
    data = download(url)
    digest = hashlib.sha256(data).hexdigest()
    if download(url + ".sha256").decode("utf-8-sig").split() != [digest, name]:
        raise ValueError(f"Invalid checksum for {plugin}")
    if version == source["version"] and digest != source["artifact"]["sha256"]:
        raise ValueError(f"Refusing a changed package for {plugin} {version}")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
    if manifest["pluginId"] != source["pluginId"] or manifest["version"] != version:
        raise ValueError(f"Unexpected manifest for {plugin}")
    # Keep reviewed permissions, trust and capability declarations. Catalog.Build
    # re-downloads and validates the files against them before anything is committed.
    return dict(source, version=version, channel="stable", pluginApi=manifest["pluginApi"],
                artifact={"sha256": digest, "url": url})


def download(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


if __name__ == "__main__":
    changes = {}
    for plugin, repo in [("MineRewind", "FolderRewind-Plugin-Minecraft"),
                         ("TextRewind", "FolderRewind-Plugin-Text")]:
        path = Path("source") / f"com.folderrewind.{plugin.lower()}.json"
        source = json.loads(path.read_text(encoding="utf-8"))
        release = json.loads(subprocess.check_output(["gh", "api", f"repos/Leafuke/{repo}/releases/latest"]))
        entry = update(plugin, repo, source, release, download)
        if entry != source:
            changes[path] = entry
    for path, entry in changes.items():
        path.write_text(json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{entry['pluginId']} {entry['version']} {entry['artifact']['sha256']}")
