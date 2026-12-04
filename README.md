# Advent of Code

My [Advent of Code](https://adventofcode.com/) solutions. The language and platform vary by year, and can change within a year.

## Years

| Year | Language / platform |
|---|---|
| [2026](2026/) | Microsoft BASIC 2.0 on a Macintosh SE (so far) |

## Layout

- `YEAR/`: solutions for that year.
- `tools/`: helper tools shared across years.
- `inputs/`: downloaded puzzle inputs (gitignored; Advent of Code asks that inputs not be shared).

## floppybuild

`tools/floppybuild.py` downloads puzzle inputs and moves files on and off HFS floppy images, for solutions written on a vintage Macintosh. The disk images are served to the Mac by a [BMOW Floppy Emu](https://www.bigmessowires.com/floppy-emu/). Listings copied off a disk are stored in git with LF line endings.

### Setup

1. `pip install -r requirements.txt`
2. Create `floppybuild.local.yaml` (gitignored) to override the committed defaults in `floppybuild.yaml`. The image must be an existing HFS image, such as a copy of a blank 800K image.
3. Provide the adventofcode.com `session` cookie (see `download` below).

Example `floppybuild.local.yaml`:

```yaml
image: 'E:\path\to\Transfer.dsk'
dest: 2026
```

| Config key | Meaning |
|---|---|
| `image` | Disk image used by every command when `--image` isn't given. |
| `dest` | Folder `extract` writes to when `--dest` isn't given, relative to the repo root. |

### Usage

Run commands as `python tools/floppybuild.py COMMAND [options]`; add `-h` to any command for help.

Options shared by all commands:

| Option | Meaning |
|---|---|
| `--image PATH` | Disk image to use. If omitted: the `AOC_IMAGE` environment variable, then `image` from the config. |
| `-y`, `--yes` | Skip confirmation prompts. |
| `-n`, `--dry-run` | Show what would change without downloading or writing anything (no image backup is made either). |

Every write asks for confirmation unless `-y` is given. Before the image is changed, a timestamped copy is saved in `backups/` (gitignored).

#### `download YEAR DAY`

Downloads a puzzle input to `inputs/YEAR/input12-DAY.txt`. If that file already exists, nothing is downloaded.

| Option | Meaning |
|---|---|
| `-c`, `--session-cookie VALUE` | adventofcode.com `session` cookie value. If omitted: the `AOC_SESSION` environment variable, then a `.aoc-session` file in the repo root (gitignored). |
| `--add` | Also add the input to the image, as `add` does. |

Example: `python tools/floppybuild.py download 2026 2 --add`

#### `add FILE...`

Adds files to the image, replacing any with the same name. All other files, folders and the volume name are kept. Filenames must be 31 characters or fewer and must not contain `:`.

By default each file is treated as text: line endings are converted to CR, a final CR is added if missing (MS BASIC ignores an unterminated last line), and type/creator come from the extension:

| Extension | Type/creator | Opens in |
|---|---|---|
| `.bas` | `TEXT`/`MSBB` | Microsoft BASIC |
| anything else | `TEXT`/`ttxt` | TeachText |

| Option | Meaning |
|---|---|
| `--binary` | Copy bytes as-is (no line-ending conversion), with type/creator `????`/`????`. Only the data fork is written, so files that need a resource fork (such as applications) won't work. |
| `--type CODE` | Override the Mac file type (exactly 4 characters, such as `TEXT` or `APPL`). |
| `--creator CODE` | Override the Mac creator code, which selects the app that opens the file (exactly 4 characters, such as `MSBB`). |

Example: `python tools/floppybuild.py add 2026/solution12-1a.bas`

#### `extract`

Copies the image's `TEXT` files into the repo, converting CR to LF and Mac Roman to UTF-8. Files whose names start with `input` are skipped. Unchanged files aren't rewritten.

| Option | Meaning |
|---|---|
| `--dest DIR` | Destination folder, relative to the current folder. If omitted: `dest` from the config, then the repo root. |

Example: `python tools/floppybuild.py extract --dest 2026 -n`
