import json
import os
import sys
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import Center, Horizontal, Vertical
from textual.widgets import Button, Static

CACHE_FILE = Path.home() / ".little_cleaner_cache.json"
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}


def scan_empty(root: Path) -> tuple[list[str], list[str]]:
    empty_files: list[str] = []
    empty_dirs: list[str] = []

    def _skip(part: str) -> bool:
        return part in SKIP_DIRS or part.startswith(".")

    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        dirnames[:] = [d for d in dirnames if not _skip(d)]
        current = Path(dirpath)

        if any(_skip(part) for part in current.relative_to(root).parts):
            continue

        for name in filenames:
            if name.startswith("."):
                continue
            fp = current / name
            try:
                if fp.is_file() and not fp.is_symlink() and fp.stat().st_size == 0:
                    empty_files.append(str(fp))
            except OSError:
                pass

        if current != root:
            try:
                entries = [e for e in current.iterdir() if not _skip(e.name)]
                remaining = [
                    e for e in entries
                    if str(e) not in empty_files and str(e) not in empty_dirs
                ]
                if not remaining:
                    empty_dirs.append(str(current))
            except OSError:
                pass

    return sorted(empty_files), sorted(empty_dirs, key=len, reverse=True)


def delete_items(files: list[str], dirs: list[str]) -> tuple[int, int]:
    removed_files = 0
    removed_dirs = 0

    for f in files:
        p = Path(f)
        try:
            if p.is_file() and p.stat().st_size == 0:
                p.unlink()
                removed_files += 1
        except OSError:
            pass

    for d in sorted(dirs, key=len, reverse=True):
        p = Path(d)
        try:
            if p.is_dir():
                p.rmdir()
                removed_dirs += 1
        except OSError:
            pass

    return removed_files, removed_dirs


class CleanerPopup(App[str]):
    CSS = """
    Screen {
        background: #141413;
        color: #ECE9E1;
        align: center middle;
    }
    #dialog {
        width: 60;
        max-width: 92%;
        height: auto;
        border: round #D97757;
        background: #1B1B19;
        padding: 1 2;
    }
    #title {
        color: #D97757;
        text-style: bold;
        margin-bottom: 1;
    }
    #summary {
        color: #9E9B93;
        margin-bottom: 1;
    }
    #buttons {
        height: auto;
        align: center middle;
    }
    Button {
        margin: 0 1;
        min-width: 10;
    }
    #btn_yes {
        background: #6BBF73;
        color: #141413;
        text-style: bold;
    }
    #btn_no {
        background: #2E2D2A;
        color: #ECE9E1;
    }
    #btn_view {
        background: #D97757;
        color: #141413;
        text-style: bold;
    }
    """

    def __init__(self, files: list[str], dirs: list[str]) -> None:
        super().__init__()
        self.files = files
        self.dirs = dirs

    def compose(self) -> ComposeResult:
        with Center():
            with Vertical(id="dialog"):
                yield Static("Mag little cleaner alle lege bestanden wissen?", id="title")
                yield Static(
                    f"Gevonden: {len(self.files)} lege bestanden en {len(self.dirs)} lege mappen",
                    id="summary",
                )
                with Horizontal(id="buttons"):
                    yield Button("Ja", id="btn_yes")
                    yield Button("Nee", id="btn_no")
                    yield Button("Bekijk", id="btn_view")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        choice = {
            "btn_yes": "yes",
            "btn_no": "no",
            "btn_view": "view",
        }.get(event.button.id or "", "no")
        self.exit(choice)


def main() -> None:
    args = sys.argv[1:]

    if args and args[0] in ("-y", "-n"):
        if not CACHE_FILE.exists():
            print("Geen opgeslagen scan gevonden. Draai eerst: lc")
            sys.exit(1)

        data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        CACHE_FILE.unlink(missing_ok=True)

        if args[0] == "-n":
            print("Geannuleerd. Er is niets gewist.")
            return

        rf, rd = delete_items(data.get("files", []), data.get("dirs", []))
        print(f"Klaar: {rf} lege bestanden en {rd} lege mappen gewist.")
        return

    if args != ["start"]:
        print("Gebruik: lc start | lc -y | lc -n")
        sys.exit(1)

    files, dirs = scan_empty(Path.cwd())
    if not files and not dirs:
        print("Geen lege bestanden of mappen gevonden.")
        return

    choice = CleanerPopup(files, dirs).run()

    if choice == "yes":
        rf, rd = delete_items(files, dirs)
        print(f"Klaar: {rf} lege bestanden en {rd} lege mappen gewist.")
    elif choice == "view":
        CACHE_FILE.write_text(
            json.dumps({"files": files, "dirs": dirs}, indent=2),
            encoding="utf-8",
        )
        os.system("clear")
        print("Lege bestanden:")
        for f in files:
            print(f"  [bestand] {f}")
        print("\nLege mappen:")
        for d in dirs:
            print(f"  [map]     {d}")
        print("\nKies nu met: lc -y (wissen) of lc -n (annuleren)")
    else:
        print("Geannuleerd. Er is niets gewist.")


if __name__ == "__main__":
    main()
