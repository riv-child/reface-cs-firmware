#!/usr/bin/env python3
"""Verify two builds and rejection cases using a user-supplied Yamaha ZIP."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from patch import APP_NAME, CODESIGN, DAT_RESOURCE, MANIFEST, STEM, verify_bytes
from yamaha_format import image_checksums_valid, reconstruct


def run_patch(source, output, firmware_only=False):
    command = [sys.executable, "-B", str(MANIFEST.with_name("patch.py")), str(source), "-o", str(output)]
    if firmware_only:
        command.append("--firmware-only")
    return subprocess.run(command, capture_output=True, text=True)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("yamaha_zip", type=Path)
    parser.add_argument("--firmware-only", action="store_true", help="skip macOS app checks")
    args = parser.parse_args()
    release = json.loads(MANIFEST.read_text(encoding="utf-8"))
    stock, stable = release["stock"], release["stable"]
    original_zip = args.yamaha_zip.read_bytes()
    verify_bytes("Verification input ZIP", original_zip, stock["zip"])

    with TemporaryDirectory(prefix="reface-cs-verify-") as scratch:
        root = Path(scratch)
        first, second = root / "first", root / "second"
        result = run_patch(args.yamaha_zip, first, args.firmware_only)
        require(result.returncode == 0, result.stderr)
        print(result.stdout, end="")
        result = run_patch(args.yamaha_zip, second, firmware_only=True)
        require(result.returncode == 0, result.stderr)

        rom, dat = [(first / f"{STEM}.{ext}").read_bytes() for ext in ("bin", "dat")]
        verify_bytes("Generated ROM", rom, stable["rom"])
        verify_bytes("Generated DAT", dat, stable["dat"])
        require((second / f"{STEM}.bin").read_bytes() == rom, "Repeated ROM differs")
        require((second / f"{STEM}.dat").read_bytes() == dat, "Repeated DAT differs")
        events, _, decoded = reconstruct(dat)
        require(len(events) == 139 and decoded == rom and image_checksums_valid(rom),
                "Generated DAT round-trip or ROM checksum failed")
        print("PASS repeated ROM/DAT, 139 SysEx events, and Yamaha ROM checksums")

        if not args.firmware_only:
            app = first / f"{APP_NAME}.app"
            subprocess.run([CODESIGN, "--verify", "--strict", str(app)], check=True)
            require((app / DAT_RESOURCE).read_bytes() == dat, "Embedded DAT differs")
            print("PASS on-disk app signature and exact embedded DAT")

        corrupt = root / "corrupt.zip"
        corrupt.write_bytes(original_zip[:-1] + bytes([original_zip[-1] ^ 1]))
        wrong_version = root / "unsupported.dat"
        wrong_version.write_bytes(dat)
        for source in (corrupt, wrong_version):
            rejected = root / "rejected"
            result = run_patch(source, rejected, firmware_only=True)
            require(result.returncode != 0 and "Unsupported Yamaha ZIP" in result.stderr
                    and not rejected.exists(), f"Input rejection failed: {source.name}")
        result = run_patch(args.yamaha_zip, first, firmware_only=True)
        require(result.returncode != 0 and (first / f"{STEM}.dat").read_bytes() == dat,
                "Existing output protection failed")
        verify_bytes("Unchanged Yamaha ZIP", args.yamaha_zip.read_bytes(), stock["zip"])
        print("PASS tampered ZIP, unsupported DAT, existing output, and original ZIP protection")


if __name__ == "__main__":
    main()
