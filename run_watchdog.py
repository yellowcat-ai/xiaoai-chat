"""Launch watchdog.ps1 with no console window at all.

Why this file exists
--------------------
The scheduled task used to run powershell.exe directly:

    powershell.exe -WindowStyle Hidden -File watchdog.ps1

-WindowStyle Hidden only hides the window *after* Windows has created a
console host for the process. Because the task principal is Interactive,
that console host appears on the user's desktop, so a black box flashed
on every scheduled run (the task runs every 5 minutes).

Fix: Task Scheduler now runs this file with pythonw.exe.

  * pythonw.exe is a GUI-subsystem binary, so no console is allocated for it.
  * The child powershell.exe is started with CREATE_NO_WINDOW (0x08000000),
    which suppresses its console allocation entirely.

Net effect: zero windows, and watchdog.ps1 keeps working unchanged.
"""

import os
import subprocess
import sys
import time

PS = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
SCRIPT = r"D:\workspace-wuyc\xiaoai-chat\watchdog.ps1"
LAUNCH_LOG = r"D:\workspace-wuyc\xiaoai-chat\watchdog-launch.log"

CREATE_NO_WINDOW = 0x08000000

# Keep below the task's ExecutionTimeLimit (PT4M) so we never get force-killed.
TIMEOUT_SECONDS = 170


def log(message: str) -> None:
    """Append a line to the launcher log. Only used on abnormal paths."""
    try:
        with open(LAUNCH_LOG, "a", encoding="utf-8") as handle:
            handle.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), message))
    except Exception:
        pass


def main() -> int:
    if not os.path.isfile(SCRIPT):
        log("ERROR watchdog.ps1 not found at %s" % SCRIPT)
        return 1

    try:
        completed = subprocess.run(
            [
                PS,
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy",
                "Bypass",
                "-WindowStyle",
                "Hidden",
                "-File",
                SCRIPT,
            ],
            creationflags=CREATE_NO_WINDOW,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=TIMEOUT_SECONDS,
        )
        if completed.returncode != 0:
            log("WARN watchdog.ps1 exited with code %d" % completed.returncode)
        return 0
    except subprocess.TimeoutExpired:
        log("ERROR watchdog.ps1 exceeded %ds, child killed" % TIMEOUT_SECONDS)
        return 1
    except Exception as exc:  # noqa: BLE001 - launcher must never crash loudly
        log("ERROR failed to start watchdog.ps1: %r" % (exc,))
        return 1


if __name__ == "__main__":
    sys.exit(main())
