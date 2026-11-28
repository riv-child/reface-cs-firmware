#!/usr/bin/env python3
"""Reproduce Reface CS 1.1.0 locally from Yamaha's exact Mac updater ZIP."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import plistlib
import shutil
import stat
import subprocess
import sys
from zipfile import BadZipFile, ZipFile

from yamaha_format import finalize_checksums, image_checksums_valid, reconstruct, repack_dat


MANIFEST = Path(__file__).with_name("release.json")
STOCK_APP = "reface_updater_CSDX_v130-3_mac/reface updater.app"
DAT_RESOURCE = "Contents/Resources/reface updater.dat"
APP_NAME = "Reface CS 1.1.0 Updater"
STEM = "reface_CS_1.1.0"
CODESIGN = "/usr/bin/codesign"


def verify_bytes(label, data, expected):
    digest = sha256(data).hexdigest()
    if len(data) != expected["bytes"] or digest != expected["sha256"]:
        raise ValueError(f"{label} mismatch (SHA-256 {digest}). Expected {expected['sha256']}.")
    return digest


def patch_firmware(stock_dat, release):
    stock = release["stock"]
    target = release["stable"]
    verify_bytes("Yamaha CS DAT", stock_dat, stock["dat"])
    events, chunks, stock_rom = reconstruct(stock_dat)
    verify_bytes("Yamaha CS ROM", stock_rom, stock["rom"])
    if not image_checksums_valid(stock_rom):
        raise ValueError("Yamaha CS ROM checksum failed")

    rom = bytearray(stock_rom)
    previous_end = 0
    for hex_offset, hex_bytes in release["patches"]:
        offset, replacement = int(hex_offset, 16), bytes.fromhex(hex_bytes)
        end = offset + len(replacement)
        if not replacement or not previous_end <= offset < end <= len(rom) - 8:
            raise ValueError(f"Invalid patch range at {hex_offset}")
        rom[offset:end] = replacement
        previous_end = end
    finalize_checksums(rom)
    rom = bytes(rom)
    verify_bytes("1.1.0 ROM", rom, target["rom"])
    if not image_checksums_valid(rom):
        raise ValueError("1.1.0 ROM checksum failed")

    dat, changed_events = repack_dat(stock_dat, events, chunks, rom)
    verify_bytes("1.1.0 DAT", dat, target["dat"])
    output_events, _, decoded_rom = reconstruct(dat)
    if output_events != events or decoded_rom != rom or changed_events != release["changed_events"]:
        raise ValueError("1.1.0 DAT failed the packet layout or ROM round-trip check")
    return rom, dat


def build_mac_app(source, app, dat, expected_dat):
    prefix = STOCK_APP + "/"
    for member in source.infolist():
        if not member.filename.startswith(prefix):
            continue
        relative = member.filename[len(prefix):]
        if relative.startswith("Contents/_CodeSignature/") or relative == "Contents/CodeResources":
            continue
        path = app / relative
        if member.is_dir():
            path.mkdir(parents=True, exist_ok=True)
            continue

        mode = member.external_attr >> 16
        if not stat.S_ISREG(mode):
            raise ValueError(f"Unexpected updater member type: {relative}")
        data = source.read(member)
        if relative == DAT_RESOURCE:
            data = dat
        elif relative == "Contents/Info.plist":
            metadata = plistlib.loads(data)
            metadata.update(
                CFBundleName=APP_NAME,
                CFBundleDisplayName=APP_NAME,
                CFBundleIdentifier="local.reface.cs.v110",
                RefaceFirmwareVersion="1.1.0",
            )
            data = plistlib.dumps(metadata)
        path.write_bytes(data)
        path.chmod(0o755 if mode & stat.S_IXUSR and relative.startswith("Contents/MacOS/") else 0o644)

    subprocess.run([CODESIGN, "--force", "--sign", "-", str(app)], check=True)
    subprocess.run([CODESIGN, "--verify", "--strict", str(app)], check=True)
    verify_bytes("Mac app embedded 1.1.0 DAT", (app / DAT_RESOURCE).read_bytes(), expected_dat)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("yamaha_zip", type=Path, help="Yamaha CS/DX V1.30-3 Mac updater ZIP")
    parser.add_argument("-o", "--output", type=Path, default=Path.home() / "reface-cs-1.1.0-output",
                        help="new output directory (default: ~/reface-cs-1.1.0-output)")
    parser.add_argument("--firmware-only", action="store_true", help="write only verified ROM and DAT")
    args = parser.parse_args()
    if not args.firmware_only and sys.platform != "darwin":
        parser.error("Mac app creation requires macOS. Use --firmware-only for ROM and DAT.")
    try:
        release = json.loads(MANIFEST.read_text(encoding="utf-8"))
        stock = release["stock"]["zip"]
        with args.yamaha_zip.open("rb") as file:
            archive_bytes = file.read(stock["bytes"] + 1)
        verify_bytes("Unsupported Yamaha ZIP", archive_bytes, stock)
        with ZipFile(BytesIO(archive_bytes)) as archive:
            rom, dat = patch_firmware(archive.read(f"{STOCK_APP}/{DAT_RESOURCE}"), release)
            args.output.mkdir()
            try:
                (args.output / f"{STEM}.bin").write_bytes(rom)
                (args.output / f"{STEM}.dat").write_bytes(dat)
                if not args.firmware_only:
                    build_mac_app(archive, args.output / f"{APP_NAME}.app", dat, release["stable"]["dat"])
            except BaseException:
                shutil.rmtree(args.output)
                raise
    except (OSError, ValueError, BadZipFile, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Verified Reface CS 1.1.0 output in {args.output.resolve()}")
    print(f"ROM SHA-256  {sha256(rom).hexdigest()}")
    print(f"DAT SHA-256  {sha256(dat).hexdigest()}")
    if not args.firmware_only:
        print("Mac app signature and embedded DAT verified.")


if __name__ == "__main__":
    main()
