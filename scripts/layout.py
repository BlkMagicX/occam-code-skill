"""Extend one research project directory or inspect the tree for surplus artifacts."""
import argparse
import os
import re
from pathlib import Path, PureWindowsPath


AREAS = {
    "experiment": "experiments",
    "method": "core",
    "output": "outputs",
    "model": "models",
    "features": "models",
    "data": "data",
    "configs": "configs",
}
MODEL_ID = re.compile(r"[^/\\]+-M[0-9]+")
MODEL_ARTIFACTS = {".safetensors", ".ckpt", ".pt", ".pth", ".onnx", ".gguf", ".npy", ".npz"}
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
        raise ValueError("experiment, method, output, model, and features each take one name; data and configs take none")
    if args.condition and args.area not in {"output", "features"}:
        raise ValueError("--condition applies only to output or features")
    if args.area in {"model", "features"} and not MODEL_ID.fullmatch(args.name):
        raise ValueError("use a model ID in <short-name>-M<number> form, for example llama-M1")
    if args.area == "method" and args.name.casefold() == "mainline.md":
        raise ValueError("core/mainline.md is reserved for the user-uploaded mainline document")
    parts = [AREAS[args.area]]
    if named:
        parts.append(args.name)
    if args.area == "features":
        parts.append("features")
    if args.condition:
        parts.append(args.condition)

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
        descend = []
        for name in sorted(dirs):
            if name in SKIP or (here / name).is_symlink():
                continue
            if name in CACHES:
                print(f"{relative / name}/  [generated cache or notebook checkpoints]")
                count += 1
            else:
                if relative == Path("models") and not MODEL_ID.fullmatch(name):
                    print(f"{relative / name}/  [expected a <short-name>-M<number> model directory]")
                    count += 1
                if relative.parts[:1] == ("outputs",) and name == "features":
                    print(f"{relative / name}/  [review reusable features for storage with their model]")
                    count += 1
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
            elif relative == Path("models"):
                reason = "review model files for placement in a numbered model directory"
            elif path.parts[0] == "outputs" and path.suffix.lower() in MODEL_ARTIFACTS:
                reason = "review model artifacts or arrays for storage with their model"
            elif path.parts[0] == "outputs" and path.suffix.lower() in {".pdf", ".png", ".svg", ".jpg", ".jpeg"}:
                reason = "review rendered figures for placement outside the experimental data directory"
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
    add.add_argument("name", nargs="?", type=component, help="experiment name, method name, or model ID")
    add.add_argument("--condition", type=component, help="comparison condition for readable output or model features")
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
