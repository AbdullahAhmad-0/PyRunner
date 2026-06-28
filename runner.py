#!/usr/bin/env python3

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

CONFIG_NAME = "scripts.json"


def get_global_scripts_path():
    """Return path to global scripts.json (next to runner.py in scripts/)."""
    return Path(__file__).parent / "scripts" / CONFIG_NAME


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
    print("global scripts:", get_global_scripts_path())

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
        print("       Run 'runner.py list' to see available scripts.")
        sys.exit(1)

    command = source[name]
    print(f"> [{source_label}] {command}\n")

    result = subprocess.run(command, shell=True)
    sys.exit(result.returncode)


def main():
    parser = argparse.ArgumentParser(
        prog="runner.py",
        description="PyRunner — lightweight cross-platform script runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  runner.py build                          run 'build' (local first, then global)
  runner.py --local build                  run 'build' from local scripts only
  runner.py --global build                 run 'build' from global scripts only
  runner.py --file ./cfg/scripts.json build  run 'build' from custom file
  runner.py list                           list all scripts
  runner.py list --local                   list local scripts only
  runner.py list --global                  list global scripts only
        """,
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
        help="Use global scripts/scripts.json only",
    )
    scope.add_argument(
        "--file", "-f",
        metavar="PATH",
        help="Use a custom scripts.json file",
    )

    args = parser.parse_args()

    local_scripts, global_scripts, custom_scripts = resolve_scripts(args)

    # "list" as positional or --list flag
    if args.script == "list" or args.script is None and not (local_scripts or global_scripts or custom_scripts):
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