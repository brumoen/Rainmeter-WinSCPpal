"""Build the .rmskin package for the skin in this repository.

usage:  python build_rmskin.py              build Packages/<Skin>_<Version>.rmskin
        python build_rmskin.py --version    print the version from the skin's .ini

The skin name is the name of the .ini file next to this script (PuTTYpal.ini
gives PuTTYpal), and the version is read from its [Metadata] section. If there
is more than one .ini here, choose the main one with --skin NAME.

The package holds the .ini files next to this script, LICENSE and everything
in @Resources. Nothing else in the repository is included.

If @Resources/Variables.inc exists, the package tells the Skin Installer to
keep the user's values in it when the skin is upgraded.

The packaged Sessions.inc is an empty placeholder (no session names), made by
running a copy of the skin's own generator against a registry key that does
not exist. The skin writes the real list on first load.

A .rmskin is a zip containing RMSKIN.ini and Skins/<Skin>/..., followed by a
16-byte Rainmeter footer: int64 zip size, 1 flag byte, "RMSKIN\\0".
"""
import argparse
import io
import re
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "Packages"
MIN_RAINMETER = "4.3"
SESSIONS = "@Resources/Sessions.inc"
VARIABLES = "@Resources/Variables.inc"
NOT_SKIN_INIS = {"desktop.ini", "rmskin.ini"}


def skin_inis() -> list:
    return sorted(p for p in ROOT.glob("*.ini") if p.name.lower() not in NOT_SKIN_INIS)


def find_skin(requested):
    names = [p.stem for p in skin_inis()]
    if requested:
        if requested not in names:
            raise SystemExit(f"no {requested}.ini next to build_rmskin.py")
        return requested
    if len(names) != 1:
        raise SystemExit(f"expected one .ini next to build_rmskin.py, found {names}; use --skin")
    return names[0]


def read_metadata(skin: str) -> dict:
    raw = (ROOT / f"{skin}.ini").read_bytes()
    # Rainmeter accepts both UTF-8 and UTF-16 skin files.
    text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    section = re.search(r"(?ims)^\[Metadata\][ \t]*\r?$(.*?)(?=^\[|\Z)", text)
    if not section:
        raise SystemExit(f"{skin}.ini has no [Metadata] section")
    meta = {}
    for line in section.group(1).splitlines():
        key, sep, value = line.partition("=")
        if sep and not key.lstrip().startswith(";"):
            meta[key.strip().lower()] = value.strip()
    return meta


def read_version(skin: str) -> str:
    version = read_metadata(skin).get("version", "")
    # The version ends up in a file name and a git tag, so keep it to numbers.
    if not re.fullmatch(r"\d+(\.\d+){0,3}", version):
        raise SystemExit(f"{skin}.ini: Version={version!r} must be numbers and dots, for example 1.2")
    return version


def placeholder_sessions() -> bytes:
    # Work on bytes so the generator's line endings are preserved exactly.
    gen = (ROOT / "@Resources" / "Generate-Sessions.ps1").read_bytes()
    gen, n = re.subn(rb"(?m)^\$keyPath = '.*'",
                     lambda m: b"$keyPath = 'HKCU:\\Software\\NoSuchKey\\Sessions'", gen)
    if n != 1:
        raise SystemExit("could not find the $keyPath line in Generate-Sessions.ps1")
    with tempfile.TemporaryDirectory() as tmp:
        script, out = Path(tmp, "gen.ps1"), Path(tmp, "Sessions.inc")
        script.write_bytes(gen)
        result = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                                 "-File", str(script), "-OutFile", str(out)],
                                capture_output=True, text=True, errors="replace")
        if result.returncode != 0 or not out.is_file():
            raise SystemExit(f"Generate-Sessions.ps1 failed:\n{result.stdout}{result.stderr}")
        return out.read_bytes()


def package_files() -> list:
    resources = [p for p in (ROOT / "@Resources").rglob("*") if p.is_file()]
    license_file = ROOT / "LICENSE"
    if not license_file.is_file():
        raise SystemExit("LICENSE is missing; the package has to include it")
    return skin_inis() + [license_file] + sorted(resources)


def build(skin: str) -> Path:
    meta = read_metadata(skin)
    version = read_version(skin)
    rmskin_ini = (
        "[rmskin]\r\n"
        f"Name={skin}\r\n"
        f"Author={meta.get('author', '')}\r\n"
        f"Version={version}\r\n"
        "LoadType=Skin\r\n"
        f"Load={skin}\\{skin}.ini\r\n"
        f"MinimumRainmeter={MIN_RAINMETER}\r\n"
    )
    if (ROOT / VARIABLES).is_file():
        rmskin_ini += f"VariableFiles={skin}\\" + VARIABLES.replace("/", "\\") + "\r\n"
    placeholder = placeholder_sessions()

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("RMSKIN.ini", rmskin_ini.encode("utf-8"))
        for f in package_files():
            rel = f.relative_to(ROOT).as_posix()
            if rel.lower() != SESSIONS.lower():  # never ship a local session list
                z.write(f, f"Skins/{skin}/{rel}")
        z.writestr(f"Skins/{skin}/{SESSIONS}", placeholder)

    zip_bytes = buf.getvalue()
    footer = struct.pack("<qB", len(zip_bytes), 0) + b"RMSKIN\x00"
    OUT_DIR.mkdir(exist_ok=True)
    out = OUT_DIR / f"{skin}_{version}.rmskin"
    out.write_bytes(zip_bytes + footer)
    return out


def main():
    parser = argparse.ArgumentParser(description="Build the .rmskin package for this skin.")
    parser.add_argument("--skin", help="main skin name, if there is more than one .ini")
    parser.add_argument("--version", action="store_true", help="print the version and exit")
    args = parser.parse_args()

    skin = find_skin(args.skin)
    if args.version:
        sys.stdout.write(read_version(skin))  # no newline: Windows would add a CR
        return
    out = build(skin)
    print(f"{out.relative_to(ROOT).as_posix()}  {out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
