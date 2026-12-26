import argparse
import shutil
import stat
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent / "guardrails" / "rules"
DEFAULT_FILES = ["ruff.toml", "semgrep.yaml"]
HOOK_NAME = "pre-commit"


def install_hook(dest: Path, force: bool = False) -> str:
    git_dir = dest / ".git"
    if not git_dir.exists():
        return f"skipped hook (no .git at {dest})"
    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    target = hooks_dir / HOOK_NAME
    if target.exists() and not force:
        return f"kept existing {target}"
    src = RULES_DIR / HOOK_NAME
    shutil.copyfile(src, target)
    target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return f"wrote {target}"


def init(dest: Path, force: bool = False, install_pre_commit: bool = True) -> int:
    dest.mkdir(parents=True, exist_ok=True)
    for name in DEFAULT_FILES:
        src = RULES_DIR / name
        target = dest / name
        if target.exists() and not force:
            print(f"kept existing {target}")
            continue
        shutil.copyfile(src, target)
        print(f"wrote {target}")
    if install_pre_commit:
        print(install_hook(dest, force=force))
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="platform-sdk")
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="Write default ruff/semgrep configs and hook")
    p_init.add_argument("--path", default=".", help="Target project directory")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing files")
    p_init.add_argument("--no-hook", action="store_true", help="Skip pre-commit hook")
    args = parser.parse_args()

    if args.command == "init":
        raise SystemExit(
            init(
                Path(args.path).resolve(),
                force=args.force,
                install_pre_commit=not args.no_hook,
            )
        )


if __name__ == "__main__":
    main()
