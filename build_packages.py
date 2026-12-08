#!/usr/bin/env python3
"""Rebuild the wallabag TOS 7 Docker package (dual-arch) deterministically.

Standalone rebuild of the submitted package, trimmed from the packaging
pipeline: renders the 4 package files from src/wallabag/ and packs
dist/wallabag/<platform>/wallabag-fe2131art.tar.gz plus its .sha256
sidecar, for x86_64 and aarch64. The tar is built deterministically
(fixed mtime/uid/gid, sorted names, gzip mtime 0), so rebuilding the
same sources reproduces the submitted sha256 exactly:

  x86_64  978110729295b2af42dd4c7263463f68265ea28e9d2ad23478d0edcaa4e62acd
  aarch64 3d158eea94e726c14cc025b8a4ec86fb1ed221432e786470a86fbac3a186db03

Usage:
  python3 build_packages.py [--publisher "Developer Name"]
The publisher MUST match the developer name registered on
https://developer.terra-master.com.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import shutil
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "src" / "wallabag"
DIST = HERE / "dist" / "wallabag"
PLATFORMS = ("x86_64", "aarch64")

APP_ID = "wallabag-fe2131art"
VERSION = "2.6.19"
HOST_PORT = 18130
HELP_URL = "https://doc.wallabag.org/admin/installation/installation/"
OFFICIAL_URL = "https://www.wallabag.org/"


def config_ini(publisher: str, platform: str) -> str:
    cfg = {
        "id": APP_ID,
        "icon": f"/images/icons/{APP_ID}.svg",
        "publisher": publisher,
        "path": "http://${ip}:%d" % HOST_PORT,
        "exec": True,
        "open_path": True,
        "resize": True,
        "maxmin": True,
        "width": 0,
        "height": 0,
        "help": HELP_URL,
        "version": VERSION,
        "beta": False,
        "low_version": "TOS7.0",
        "category": ["Utilities"],
        "depend": ["DockerEngine"],
        "relation": ["docker", "DockerEngine"],
        "platform": platform,
        "official": OFFICIAL_URL,
        "application_type": "docker",
        "system_id": "",
        "package": "",
        "compose_project": APP_ID,
        "user": APP_ID,
        "allow_open_in_mobile": False,
    }
    return json.dumps(cfg, indent=2, ensure_ascii=False) + "\n"


def render_files(publisher: str, platform: str) -> dict:
    lang_text = (SRC / "wallabag.lang").read_text(encoding="utf-8")
    lang_text = lang_text.replace("__PUBLISHER__", publisher)
    if publisher not in lang_text:
        raise ValueError("wallabag: lang file has no __PUBLISHER__ token")
    compose_text = (SRC / "docker-compose.yml").read_text(encoding="utf-8")
    compose_text = compose_text.replace("__APP_ID__", APP_ID)
    if APP_ID not in compose_text:
        raise ValueError("wallabag: compose file has no __APP_ID__ token")
    icon_text = (SRC / "wallabag.svg").read_text(encoding="utf-8")
    return {
        "config.ini": config_ini(publisher, platform),
        f"{APP_ID}.lang": lang_text,
        f"{APP_ID}.svg": icon_text,
        "docker-compose.yml": compose_text,
    }


def write_tar(tar_path: Path, files: dict) -> None:
    with open(tar_path, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                           mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for name in sorted(files):
                    data = files[name].encode("utf-8")
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    info.mtime = 0
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mode = 0o644
                    tar.addfile(info, io.BytesIO(data))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--publisher", default="fe2131-art")
    args = parser.parse_args()
    for platform in PLATFORMS:
        files = render_files(args.publisher, platform)
        plat_dir = DIST / platform
        if plat_dir.exists():
            shutil.rmtree(plat_dir)
        stage = plat_dir / "unpacked"
        stage.mkdir(parents=True)
        for name, text in files.items():
            with open(stage / name, "w", encoding="utf-8",
                      newline="\n") as fh:
                fh.write(text)
        tar_path = plat_dir / f"{APP_ID}.tar.gz"
        write_tar(tar_path, files)
        digest = sha256_file(tar_path)
        (plat_dir / f"{APP_ID}.tar.gz.sha256").write_text(
            f"{digest}  {APP_ID}.tar.gz\n", encoding="utf-8")
        print(f"built {tar_path}  sha256={digest}")


if __name__ == "__main__":
    main()
