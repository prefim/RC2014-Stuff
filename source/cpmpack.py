#!/usr/bin/env python3
"""cpmpack.py - package files for DOWNLOAD.COM on an RC2014 (CP/M).

  python cpmpack.py LADDER.COM LADDER.DAT
  python cpmpack.py -u 3 games.zip          (store in CP/M user 3)
  python cpmpack.py -u 3 -c ladder.txt myfolder   (one combined file)

Accepts files, folders, .zip and .tar.gz. On Windows you can also drag
files onto this script. Output goes in a "packaged" folder.
"""
import argparse, os, re, sys, tarfile, zipfile

NAME = re.compile(r"[A-Z0-9!#$%&'()+\-@^_`{}~/]{1,8}(\.[A-Z0-9!#$%&'()+\-@^_`{}~]{1,3})?")

def package(name, data, user):
    data += b"\x1a" * (-len(data) % 128)
    return "A:DOWNLOAD %s\r\nU%d\r\n:%s>%02X%02X\r\n" % (
        name, user, data.hex().upper(), len(data) & 255, sum(data) & 255)

def collect(path):
    low = path.lower()
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs.sort()
            for f in sorted(files):
                with open(os.path.join(root, f), "rb") as h:
                    yield f, h.read()
    elif low.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            for i in z.infolist():
                if not i.is_dir():
                    yield i.filename.split("/")[-1], z.read(i)
    elif low.endswith((".tar.gz", ".tgz", ".tar")):
        with tarfile.open(path) as t:
            for m in t:
                if m.isfile():
                    yield m.name.split("/")[-1], t.extractfile(m).read()
    else:
        with open(path, "rb") as h:
            yield os.path.basename(path), h.read()

def main():
    p = argparse.ArgumentParser(description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="+")
    p.add_argument("-u", "--user", type=int, default=0, choices=range(16),
                   metavar="0-15", help="CP/M user number (default 0)")
    p.add_argument("-c", "--combine", metavar="FILE",
                   help="write everything to one file")
    p.add_argument("-o", "--out", default=None, help="output folder")
    a = p.parse_args()
    out = a.out or os.path.join(
        os.path.dirname(os.path.abspath(a.paths[0])), "packaged")
    seen, done = set(), []
    for path in a.paths:
        try:
            for raw, data in collect(path):
                name = raw.upper()
                why = ("not a valid CP/M 8.3 name" if not NAME.fullmatch(name) or "/" in name
                       else "empty file" if not data
                       else "duplicate name" if name in seen else None)
                if why:
                    print("SKIPPED  %s (%s)" % (raw, why))
                    continue
                seen.add(name)
                done.append((name, len(data), package(name, data, a.user)))
        except (OSError, zipfile.BadZipFile, tarfile.TarError) as e:
            print("ERROR    %s: %s" % (path, e))
    if not done:
        print("Nothing to package.")
        return 1
    os.makedirs(out, exist_ok=True)
    def write(fn, text):
        with open(os.path.join(out, fn), "w", newline="", encoding="ascii") as h:
            h.write(text)
    for name, size, text in done:
        if not a.combine:
            write(name + ".txt", text)
        print("OK       %-12s %7d bytes" % (name, size))
    if a.combine:
        write(os.path.basename(a.combine), "".join(t for _, _, t in done))
    print("Saved in", out)
    return 0

if __name__ == "__main__":
    code = main()
    if os.name == "nt" and "PROMPT" not in os.environ:
        input("Press Enter to close")
    sys.exit(code)
