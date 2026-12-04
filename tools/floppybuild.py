"""Build Mac HFS floppy images with Advent of Code inputs and copy BASIC listings back off them."""
import argparse
import os
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

import yaml
from machfs import File, Volume

CONFIG_NAME = "floppybuild.yaml"


def find_repo_root():
    script_dir = Path(__file__).resolve().parent
    for folder in (script_dir, *script_dir.parents):
        if (folder / CONFIG_NAME).is_file():
            return folder
    sys.exit(f"{CONFIG_NAME} not found in {script_dir} or any parent folder")


REPO_ROOT = find_repo_root()
CONFIG_FILE = REPO_ROOT / CONFIG_NAME
LOCAL_CONFIG_FILE = REPO_ROOT / "floppybuild.local.yaml"
SESSION_FILE = REPO_ROOT / ".aoc-session"
INPUTS_DIR = REPO_ROOT / "inputs"
BACKUPS_DIR = REPO_ROOT / "backups"
USER_AGENT = "github.com/ethanmoffat/aoc floppybuild"
MAX_HFS_NAME = 31
# HFS Master Directory Block lives at byte 1024; the volume name (drVN) is a Pascal string at offset 36 within it.
MDB_OFFSET = 1024
MDB_VOLNAME_OFFSET = 36
# Mac (type, creator) codes: ttxt = TeachText, MSBB = Microsoft BASIC.
TEXT_CODES = (b"TEXT", b"ttxt")
UNKNOWN_CODES = (b"????", b"????")
EXTENSION_CODES = {
    ".txt": TEXT_CODES,
    ".bas": (b"TEXT", b"MSBB"),
}


class Config:
    def __init__(self, values):
        self.image = str(values.get("image") or "")
        self.dest = str(values.get("dest") or "")

    @classmethod
    def load(cls):
        values = {}
        for path in (CONFIG_FILE, LOCAL_CONFIG_FILE):
            if path.exists():
                values.update(yaml.safe_load(path.read_text()) or {})
        return cls(values)


class FloppyImage:
    def __init__(self, path):
        self.path = Path(path)
        self.raw = self.path.read_bytes()
        self.volume = Volume()
        self.volume.read(self.raw)
        # machfs ignores the on-disk volume name when reading, so restore it before writing back.
        start = MDB_OFFSET + MDB_VOLNAME_OFFSET
        self.volume.name = self.raw[start + 1:start + 1 + self.raw[start]].decode("mac_roman")

    def add_file(self, name, data, file_type, creator):
        if len(name) > MAX_HFS_NAME or ":" in name:
            sys.exit(f"invalid HFS filename: {name}")
        f = File()
        f.data = data
        f.type, f.creator = file_type, creator
        action = "replace" if name in self.volume else "add"
        self.volume[name] = f
        return action

    def text_files(self):
        return {n: f for n, f in self.volume.items() if isinstance(f, File) and f.type == b"TEXT"}

    def save(self):
        out = self.volume.write(size=len(self.raw))
        BACKUPS_DIR.mkdir(exist_ok=True)
        backup = BACKUPS_DIR / f"{self.path.stem}-{datetime.now():%Y%m%d-%H%M%S-%f}{self.path.suffix}"
        shutil.copyfile(self.path, backup)
        self.path.write_bytes(out)
        print(f"written {self.path} (backup: {backup.name})")


class AocClient:
    def __init__(self, session):
        self.session = session

    @classmethod
    def from_args(cls, cookie):
        session = cookie or os.environ.get("AOC_SESSION")
        if not session and SESSION_FILE.exists():
            session = SESSION_FILE.read_text().strip()
        if not session:
            sys.exit("no session cookie: pass -c, set AOC_SESSION, or create .aoc-session")
        return cls(session)

    def input(self, year, day):
        req = urllib.request.Request(
            f"https://adventofcode.com/{year}/day/{day}/input",
            headers={"Cookie": f"session={self.session}", "User-Agent": USER_AGENT},
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            sys.exit(f"download failed: HTTP {e.code} (expired cookie or puzzle not unlocked?)")


def input_path(year, day):
    return INPUTS_DIR / str(year) / f"input12-{day}.txt"


def confirm(prompt, assume_yes):
    if assume_yes:
        return True
    try:
        return input(f"{prompt} [y/N] ").strip().lower() == "y"
    except EOFError:
        print("\nno input available to confirm; rerun with -y to skip the prompt")
        return False


def resolve_image(args, config):
    image = args.image or os.environ.get("AOC_IMAGE") or config.image
    if not image:
        sys.exit("no image: pass --image, set AOC_IMAGE, or set \"image\" in floppybuild.local.yaml")
    return image


def four_char_code(value):
    code = value.encode("mac_roman")
    if len(code) != 4:
        raise argparse.ArgumentTypeError(f"must be exactly 4 characters: {value!r}")
    return code


def add_files(image_path, files, assume_yes, dry_run, binary=False, file_type=None, creator=None):
    image = FloppyImage(image_path)
    for path in files:
        path = Path(path)
        data = path.read_bytes()
        if not binary:
            data = data.replace(b"\r\n", b"\r").replace(b"\n", b"\r")
            # MS BASIC drops a final line that isn't CR-terminated.
            if data and not data.endswith(b"\r"):
                data += b"\r"
        default_type, default_creator = UNKNOWN_CODES if binary else EXTENSION_CODES.get(path.suffix.lower(), TEXT_CODES)
        codes = (file_type or default_type, creator or default_creator)
        action = image.add_file(path.name, data, *codes)
        print(f"{action}: {path.name} ({len(data)} bytes, {codes[0].decode('mac_roman')}/{codes[1].decode('mac_roman')})")
    if dry_run:
        print(f"dry run: {image_path} not written")
        return
    if not confirm(f"Write {image_path} (volume '{image.volume.name}')?", assume_yes):
        sys.exit("aborted")
    image.save()


def cmd_download(args, config):
    path = input_path(args.year, args.day)
    if path.exists():
        print(f"already downloaded: {path}")
    elif args.dry_run:
        AocClient.from_args(args.session_cookie)
        print(f"dry run: would download {args.year} day {args.day} to {path}")
        if args.add:
            print(f"dry run: would add {path.name} to {resolve_image(args, config)}")
        return
    else:
        data = AocClient.from_args(args.session_cookie).input(args.year, args.day)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        print(f"saved {path} ({len(data)} bytes)")
    if args.add:
        add_files(resolve_image(args, config), [path], args.yes, args.dry_run)


def cmd_add(args, config):
    add_files(resolve_image(args, config), args.files, args.yes, args.dry_run, args.binary, args.type, args.creator)


def cmd_extract(args, config):
    dest = Path(args.dest) if args.dest else REPO_ROOT / (config.dest or ".")
    image = FloppyImage(resolve_image(args, config))
    changes = {}
    for name, f in image.text_files().items():
        if name.startswith("input"):
            continue
        text = f.data.decode("mac_roman").replace("\r", "\n").encode("utf-8")
        target = dest / name
        if not target.exists() or target.read_bytes() != text:
            changes[target] = text
            print(f"{'update' if target.exists() else 'new'}: {target}")
    if not changes:
        print("nothing to extract")
        return
    if args.dry_run:
        print(f"dry run: {len(changes)} file(s) not written")
        return
    if not confirm(f"Write {len(changes)} file(s)?", args.yes):
        sys.exit("aborted")
    dest.mkdir(parents=True, exist_ok=True)
    for target, text in changes.items():
        target.write_bytes(text)
    print("done")


def main():
    parser = argparse.ArgumentParser(prog="floppybuild", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--image", help="HFS disk image (default: config / AOC_IMAGE)")
    common.add_argument("-y", "--yes", action="store_true", help="skip confirmation prompts")
    common.add_argument("-n", "--dry-run", action="store_true", help="show what would change without downloading or writing anything")

    p = sub.add_parser("download", parents=[common], help="download a puzzle input")
    p.add_argument("year", type=int)
    p.add_argument("day", type=int)
    p.add_argument("-c", "--session-cookie", help="adventofcode.com session cookie value")
    p.add_argument("--add", action="store_true", help="also add the input to the image")
    p.set_defaults(func=cmd_download)

    p = sub.add_parser("add", parents=[common], help="add files to the image")
    p.add_argument("files", nargs="+")
    p.add_argument("--binary", action="store_true", help="copy bytes as-is (no CR conversion); default type/creator ????")
    p.add_argument("--type", type=four_char_code, help="override Mac file type (default from extension: TEXT, or ???? with --binary)")
    p.add_argument("--creator", type=four_char_code, help="override Mac creator (default from extension: .bas=MSBB, else ttxt; ???? with --binary)")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("extract", parents=[common], help="copy text files off the image")
    p.add_argument("--dest", help="destination folder (default: config \"dest\" relative to the repo root)")
    p.set_defaults(func=cmd_extract)

    args = parser.parse_args()
    args.func(args, Config.load())


if __name__ == "__main__":
    main()
