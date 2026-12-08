"""Extend one research project directory or inspect the tree for surplus artifacts."""
import argparse
import os
from pathlib import Path, PureWindowsPath


AREAS = {
    "experiment": "experiments",
    "method": "core",
    "output": "outputs",
    "features": "outputs",
    "data": "data",
    "configs": "configs",
}
SKIP = {".git", ".hg", ".svn", ".venv", "node_modules"}
CACHES = {"__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".ipynb_checkpoints"}


def component(value):
    if (value in {"", ".", ".."} or "/" in value or '\\' in value
            or PureWindowsPath(value).drive):
        raise argparse.ArgumentTypeError("use a single directory name")
    return value


def extend(root, args):
    named = args.area not in {"data", "configs"}
    if named != (args.name is not None):
        raise ValueError("experiment, method, output, and features each take one name; data and configs take none")
    if args.condition and args.area not in {"output", "features"}:
        raise ValueError("--condition applies only to output or features")
    parts = [AREAS[args.area]]
    if named:
        parts.append(args.name)
    if args.condition:
        parts.append(args.condition)
    if args.area == "features":
        parts.append("features")

    target = root
    for part in parts:
        target = target / part
        if target.is_symlink():
            raise ValueError(f"cannot extend through a symbolic link: {target}")
        target.mkdir(exist_ok=True)
    print(target.relative_to(root))


def audit(root):
    def raise_error(error):
        raise error

    count = 0
    for parent, dirs, files in os.walk(root, onerror=raise_error):
        here = Path(parent)
        relative = here.relative_to(root)
        if (here / "pyvenv.cfg").is_file():
            dirs.clear()
            continue
        names = set(files)
        descend = []
        for name in sorted(dirs):
            if name in SKIP or (here / name).is_symlink():
                continue
            if name in CACHES:
                print(f"{relative / name}/  [generated cache or notebook checkpoints]")
                count += 1
            else:
                descend.append(name)
        dirs[:] = descend
        for name in sorted(files):
            path = relative / name
            if (here / name).is_symlink():
                continue
            if name in {".DS_Store", "Thumbs.db", "desktop.ini"}:
                reason = "operating system metadata"
            elif name.endswith(("~", ".bak", ".orig", ".swp", ".swo", ".rej")):
                reason = "possible editor, backup, or patch artifact"
            elif path.parts[0] == "outputs" and path.suffix.lower() in {".png", ".svg", ".jpg", ".jpeg"} and (
                path.with_suffix(".pdf").name in names
            ):
                reason = "same-stem PDF exists; confirm the additional format was requested"
            else:
                continue
            print(f"{path}  [{reason}]")
            count += 1
    print(f"{count} candidate(s) for review.")
    return 1 if count else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="existing project root (default: current directory)")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("extend", help="create only the selected directory and its parents")
    add.add_argument("area", choices=AREAS)
    add.add_argument("name", nargs="?", type=component, help="experiment or method name")
    add.add_argument("--condition", type=component, help="observed model or condition below the experiment output")
    commands.add_parser("audit", help="list possible surplus files without changing the project")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("the project root must be a directory")
        if args.command == "audit":
            return audit(root)
        extend(root, args)
        return 0
    except (OSError, ValueError) as error:
        parser.exit(2, f"layout: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
