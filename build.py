"""Build the two Blitz libraries from an extracted PaulaFrame 0.2.1 directory."""
import argparse
import hashlib
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HASHES = {
    "": "84c08f9e1f488efc4d12cb069d8dec87706bc7cf84a5f78ad91450c1840af17e",
    "_os": "3b22462f85bcc6fb95c1bc0368e8f3ca60ce3efd9377ad3d56ff088d6d85bff1",
}


def unpack(data):
    pos = 0

    def take(n):
        nonlocal pos
        pos += n
        if pos > len(data):
            raise ValueError("Truncated Hunk object")
        return data[pos-n:pos]

    def word():
        return int.from_bytes(take(4), "big")

    def expect(value):
        if word() != value:
            raise ValueError(f"Expected Hunk record {value} at {pos-4}")

    expect(999)  # UNIT
    take(4*word())
    expect(1000)  # NAME
    take(4*word())
    expect(1001)  # CODE
    code = take(4*word())
    expect(1007)  # EXT immediately after CODE, no relocations allowed
    exports = {}
    while True:
        tag = word()
        if not tag:
            break
        if tag >> 24 != 1:
            raise ValueError("Only EXT_DEF is supported")
        name = take(4*(tag & 0xffffff)).rstrip(b"\0").decode("ascii")
        offset = word()
        if offset >= len(code) or name in exports:
            raise ValueError(name)
        exports[name] = offset
    expect(1010)  # END
    if pos != len(data):
        raise ValueError("Unexpected additional hunks")
    return code, exports


def generate(data, source):
    code, exports = unpack(data)
    required = set(re.findall(r"\b_mt_\w+", re.sub(r";[^\n]*", "", source)))
    missing = required - exports.keys()
    if missing:
        raise ValueError(f"Missing exports {sorted(missing)}")
    lines = []
    start = 0
    for end, name in sorted((exports[n], n) for n in required) + [(len(code), "")]:
        for i in range(start, end, 16):
            lines.append("    dc.b " + ",".join(f"${b:02x}" for b in code[i:min(i+16,end)]))
        if name:
            lines.append(name + ":")
        start = end
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pfplayer", type=Path)
    parser.add_argument("--vasm", default="vasmm68k_mot")
    parser.add_argument("--check", action="store_true", help="check inputs without assembling")
    args = parser.parse_args()
    source = ROOT / "blitz_pfplayer.asm"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for file in (source, ROOT / "blitz.i"):
            shutil.copy(file, work)
        for variant, digest in HASHES.items():
            obj = args.pfplayer / "objects" / f"paulaframe{variant}_ptplayerklang.o"
            data = obj.read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Expected PaulaFrame 0.2.1: {obj}")
            inc = generate(data, source.read_text(encoding="ascii"))
            (work / "player.i").write_text(inc, encoding="ascii")
            print(obj.name, "verified", inc.count(":"), "symbols")
            if args.check:
                continue
            out = "pfplayer_oscompat.obj" if variant else "pfplayer.obj"
            subprocess.run([args.vasm, "-devpac", "-Fhunkexe", "-kick1hunks", "-nosym",
                            f"-DOSCOMPAT={int(bool(variant))}", "-o", out, source.name],
                           cwd=work, check=True)
        if not args.check:
            for file in work.glob("*.obj"):
                shutil.copy(file, ROOT)


if __name__ == "__main__":
    main()
