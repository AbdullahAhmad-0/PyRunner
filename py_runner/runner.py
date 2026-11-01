#!/usr/bin/env python3

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

CONFIG_NAME = "scripts.json"


def get_global_scripts_dir():
    """Return path to user global config directory (~/.pyrunner)."""
    return Path.home() / ".pyrunner"


def get_global_scripts_path():
    """
    Return path to global scripts.json.

    Priority:
      1. PYRUNNER_GLOBAL_CONFIG environment variable (if set)
      2. ~/.pyrunner/scripts.json (standard location for pip installation)
      3. Next to runner package or repository root (scripts/scripts.json)
    """
    env_config = os.getenv("PYRUNNER_GLOBAL_CONFIG")
    if env_config:
        return Path(env_config)

    user_global = get_global_scripts_dir() / CONFIG_NAME
    if user_global.exists():
        return user_global

    # Check repository root scripts/scripts.json (when running in repo)
    repo_global = Path(__file__).resolve().parent.parent / "scripts" / CONFIG_NAME
    if repo_global.exists():
        return repo_global

    # Check package-relative scripts/scripts.json (if bundled with package)
    pkg_global = Path(__file__).resolve().parent / "scripts" / CONFIG_NAME
    if pkg_global.exists():
        return pkg_global

    return user_global


def get_local_scripts_path():
    """Return path to local scripts.json (current working directory)."""
    return Path.cwd() / CONFIG_NAME


def load_scripts_from(path):
    """Load scripts from a given path. Returns empty dict if file missing."""
    p = Path(path)
    if not p.exists():
        return {}
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("scripts", {})
    except (json.JSONDecodeError, OSError) as e:
        print(f"Warning: Could not read '{p}': {e}")
        return {}


def resolve_scripts(args):
    """
    Return a tuple: (local_scripts, global_scripts, custom_scripts)
    based on the flags provided.

    Modes:
      --file PATH   → only custom file
      --local / -l  → only local
      --global / -g → only global
      (default)     → both local and global
    """
    local_scripts = {}
    global_scripts = {}
    custom_scripts = {}

    if args.file:
        custom_path = Path(args.file)
        if not custom_path.exists():
            print(f"Error: Custom file '{args.file}' not found.")
            sys.exit(1)
        custom_scripts = load_scripts_from(custom_path)
        return local_scripts, global_scripts, custom_scripts

    if args.local and not args.glob:
        local_scripts = load_scripts_from(get_local_scripts_path())
    elif args.glob and not args.local:
        global_scripts = load_scripts_from(get_global_scripts_path())
    else:
        # Default: both
        local_scripts = load_scripts_from(get_local_scripts_path())
        global_scripts = load_scripts_from(get_global_scripts_path())

    return local_scripts, global_scripts, custom_scripts


def print_section(title, scripts):
    """Print a labeled section of scripts."""
    if not scripts:
        return
    print(title)
    print("-" * len(title))
    longest = max(len(name) for name in scripts)
    for name, command in scripts.items():
        print(f"  {name.ljust(longest)}  {command}")
    print()


def list_scripts(local_scripts, global_scripts, custom_scripts):
    """Display available scripts grouped by source."""
    if custom_scripts:
        print_section("Custom Scripts", custom_scripts)
        return

    has_any = local_scripts or global_scripts
    if not has_any:
        print("No scripts found.")
        return

    print_section("Local Scripts", local_scripts)
    print_section("Global Scripts", global_scripts)


def run_script(name, local_scripts, global_scripts, custom_scripts):
    """
    Find and run a script by name.

    Priority:
      custom > local > global
    """
    if custom_scripts:
        source = custom_scripts
        source_label = "custom"
    elif name in local_scripts:
        source = local_scripts
        source_label = "local"
    elif name in global_scripts:
        source = global_scripts
        source_label = "global"
    else:
        # Build a helpful error showing where we looked
        looked_in = []
        if local_scripts is not None and not custom_scripts:
            looked_in.append("local")
        if global_scripts is not None and not custom_scripts:
            looked_in.append("global")
        if custom_scripts is not None:
            looked_in = ["custom file"]

        print(f"Error: Unknown script '{name}'.")
        if looked_in:
            print(f"       Looked in: {', '.join(looked_in)} scripts.")
        print("       Run 'pyr list' to see available scripts.")
        sys.exit(1)

    command = source[name]
    print(f"> [{source_label}] {command}\n")

    result = subprocess.run(command, shell=True)
    sys.exit(result.returncode)


def main():
    parser = argparse.ArgumentParser(
        prog="pyr",
        description="PyRunner — lightweight cross-platform script runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  pyr build                          run 'build' (local first, then global)
  pyr --local build                  run 'build' from local scripts only
  pyr --global build                 run 'build' from global scripts only
  pyr --file ./cfg/scripts.json build  run 'build' from custom file
  pyr list                           list all scripts
  pyr list --local                   list local scripts only
  pyr list --global                  list global scripts only
        """,
    )

    parser.add_argument(
        "--version", "-v",
        action="version",
        version="%(prog)s 0.1.0",
        help="Show version and exit",
    )

    parser.add_argument(
        "script",
        nargs="?",
        metavar="SCRIPT|list",
        help="Script name to execute, or 'list' to show available scripts",
    )

    scope = parser.add_mutually_exclusive_group()
    scope.add_argument(
        "--local", "-l",
        action="store_true",
        help="Use local scripts.json only (CWD)",
    )
    scope.add_argument(
        "--global", "-g",
        dest="glob",
        action="store_true",
        help="Use global scripts.json only",
    )
    scope.add_argument(
        "--file", "-f",
        metavar="PATH",
        help="Use a custom scripts.json file",
    )

    args = parser.parse_args()

    local_scripts, global_scripts, custom_scripts = resolve_scripts(args)

    # "list" as positional or --list flag
    if args.script == "list" or (args.script is None and not (local_scripts or global_scripts or custom_scripts)):
        if args.script == "list":
            list_scripts(local_scripts, global_scripts, custom_scripts)
            return
        parser.print_help()
        return

    if args.script is None:
        parser.print_help()
        return

    run_script(args.script, local_scripts, global_scripts, custom_scripts)


if __name__ == "__main__":
    main()

