#!/usr/bin/env python3
"""Pack the public-build Windows binaries into per-arch winget release zips.

Each zip contains exactly one file (catool.exe) so PortableCommandAlias points
at a stable relative path. The internal build must NOT be used here: the public
build has read/dbg51/disasm/license compiled out.

Usage:
    python tools/pack-winget-zips.py --version 1.1.2 \
        --x64 <repo>/build/catool/Release/catool.exe \
        --x86 <repo>/build-win32/catool/Release/catool.exe \
        --out ./release

Prints the SHA256 of each zip and a ready-to-paste manifest snippet.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

ARCHES = ("x64", "x86")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_binary(exe, version):
    if not os.path.isfile(exe):
        raise SystemExit("missing binary: %s" % exe)
    out = subprocess.run([exe, "--version"], capture_output=True, text=True)
    banner = (out.stdout + out.stderr).strip().splitlines()
    first = banner[0] if banner else ""
    if version not in first:
        raise SystemExit(
            "version mismatch in %s: expected %s, got %r" % (exe, version, first)
        )
    print("[INFO] banner: %s" % first)
    print("[INFO] confirm this is the PUBLIC build (no read/dbg51/disasm/license)")
    return first


def pack(exe, zip_path):
    tmpdir = tempfile.mkdtemp(prefix="catool-winget-")
    try:
        staged = os.path.join(tmpdir, "catool.exe")
        shutil.copy2(exe, staged)
        os.chmod(staged, 0o755)
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
            info = zipfile.ZipInfo("catool.exe")
            info.external_attr = 0o755 << 16
            with open(staged, "rb") as f:
                z.writestr(info, f.read())
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    return sha256(zip_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, help="public version, e.g. 1.1.2")
    ap.add_argument("--x64", required=True, help="win-x64 catool.exe (public build)")
    ap.add_argument("--x86", required=True, help="win-x86 catool.exe (public build)")
    ap.add_argument("--out", default="./release", help="output directory")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    results = {}
    for arch in ARCHES:
        exe = getattr(args, arch)
        banner = verify_binary(exe, args.version)
        name = "catool-%s-win-%s.zip" % (args.version, arch)
        zpath = os.path.join(args.out, name)
        digest = pack(exe, zpath)
        results[arch] = digest
        print("[OK] %s" % banner)
        print("     %s  sha256=%s" % (zpath, digest))

    base = "https://github.com/cachip-cn/catool/releases/download/v%s" % args.version
    print("\nPaste into CACHIP.catool.installer.yaml:\n")
    for arch in ARCHES:
        print("  - Architecture: %s" % arch)
        print("    InstallerUrl: %s/catool-%s-win-%s.zip" % (base, args.version, arch))
        print("    InstallerSha256: %s" % results[arch])
        print("    NestedInstallerFiles:")
        print("      - RelativeFilePath: catool.exe")
        print("        PortableCommandAlias: catool")


if __name__ == "__main__":
    main()
