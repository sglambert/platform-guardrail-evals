import argparse
import shutil
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent / "rules"
DEFAULT_FILES = ["ruff.toml", "semgrep.yaml"]


def init(dest: Path, force: bool = False) -> int:
    dest.mkdir(parents=True, exist_ok=True)
    for name in DEFAULT_FILES:
        src = RULES_DIR / name
        target = dest / name
        if target.exists() and not force:
            print(f"kept existing {target}")
            continue
        shutil.copyfile(src, target)
        print(f"wrote {target}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="platform-sdk")
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="Write default ruff/semgrep configs to the project root")
    p_init.add_argument("--path", default=".", help="Target project directory (default: current directory)")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing config files")
    args = parser.parse_args()

    if args.command == "init":
        raise SystemExit(init(Path(args.path).resolve(), force=args.force))


if __name__ == "__main__":
    main()
