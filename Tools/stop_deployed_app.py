"""Gracefully stop a manually launched copy before replacing the deployed binary."""
import os
from pathlib import Path
import signal
import time


def matching_processes(binary, proc_root=Path('/proc')):
    found = []
    for proc in proc_root.glob('[0-9]*'):
        try:
            if proc.stat().st_uid == os.getuid() and os.readlink(proc / 'exe') in (str(binary), str(binary) + ' (deleted)'):
                found.append(int(proc.name))
        except (OSError, ValueError):
            pass
    return found


def main():
    binary = Path.home() / 'app/BazaDomowa/BazaDomowa'
    for pid in matching_processes(binary):
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    deadline = time.monotonic() + 45
    while matching_processes(binary):
        if time.monotonic() >= deadline:
            raise SystemExit('HomeHub did not stop gracefully; binary was not replaced.')
        time.sleep(.25)
    print('No previous deployed HomeHub process is running.')


if __name__ == '__main__':
    main()
