#!/usr/bin/env python3
"""
simterm.py — a tiny simulated terminal.

Features:
- Runs system commands via your default shell.
- Built-ins: exit/quit, cd, pwd, help.
- Exits on: 'exit'/'quit', Ctrl-C, or Ctrl-D (EOF).
- Optional history if 'readline' is available (Unix/macOS).

Usage: python simterm.py
"""

import os
import sys
import shlex
import subprocess

# Optional: command history & line editing on Unix/macOS
try:
    import readline  # noqa: F401
except Exception:
    pass

PROMPT = "sim$ "

def run_shell_command(cmd: str) -> int:
    """Run a command through the system shell."""
    # shell=True uses /bin/sh on Unix, cmd.exe on Windows
    try:
        completed = subprocess.run(cmd, shell=True)
        return completed.returncode
    except KeyboardInterrupt:
        # Let Ctrl-C bubble up to exit the whole sim (as requested)
        raise

def builtin_cd(args: list[str]) -> int:
    """Change directory inside this process."""
    target = os.path.expanduser(args[0]) if args else os.path.expanduser("~")
    try:
        os.chdir(target)
    except Exception as e:
        print(f"cd: {e}", file=sys.stderr)
        return 1
    return 0

def builtin_pwd() -> int:
    print(os.getcwd())
    return 0

def show_help() -> int:
    print("Built-ins:")
    print("  exit, quit     Exit the terminal")
    print("  cd [dir]       Change directory")
    print("  pwd            Print working directory")
    print("  help           Show this help")
    print("\nAnything else is run by your system shell.")
    return 0

def main() -> int:
    try:
        while True:
            try:
                line = input(PROMPT)
            except EOFError:
                # Ctrl-D/EOF
                print()  # newline for a clean exit
                return 0
            except KeyboardInterrupt:
                # Ctrl-C exits (as requested)
                print("\nExiting.")
                return 0

            line = line.strip()
            if not line:
                continue

            # Handle exit/quit
            if line in ("exit", "quit"):
                os._exit(0)

            # Built-in: cd (needs to affect this process)
            if line.startswith("cd"):
                # Accept "cd" or "cd <path>" with flexible spacing/quoting
                parts = shlex.split(line)
                # parts[0] == 'cd'
                rc = builtin_cd(parts[1:])  # may be []
                if rc != 0:
                    pass
                continue

            # Built-ins: pwd, help
            if line == "pwd":
                builtin_pwd()
                continue
            if line == "help":
                show_help()
                continue

            # Otherwise, run via system shell
            rc = run_shell_command(line)
            # You could display rc if you want; shells usually don't unless non-zero.
            # if rc != 0:
            #     print(f"[exit status {rc}]")
    except KeyboardInterrupt:
        # In case Ctrl-C happens while a subprocess runs
        print("\nExiting.")
        return 0

if __name__ == "__main__":
    sys.exit(main())
