"""What differs between Linux, macOS and Windows: file locks, the file system of a folder, files other programs hold open.

Responsibilities:
  - Take and release the exclusive lock of an open file without waiting (`lock`, `unlock`): `flock` on Linux and macOS, the
    lock of the file's first byte on Windows
  - Name the file system a folder lies on and where it is mounted (`file_system`), a network drive of Windows as `NETWORK`
  - Read, rename or link a file that another program may have open (`retry`): Windows can refuse that, so the call waits a
    moment for a virus scanner or an indexer and then names the file to close

Design principles:
  - The callers are the same code on all three systems
  - Both locks belong to the open file, not to the process: a second open file of the same process is refused as well

This module does NOT:
  - Decide which file systems are good enough or what a held lock means (`common_locks`)

Notes:
  Linux reads the mount table `MOUNTS` (`/proc/mounts`; tests point it at a file of their own), whose octal escapes (a
  backslash and three octal digits, as for a space) are decoded and whose lines with fewer than three fields are skipped;
  macOS prints its own with `mount`. The mount of a folder is the longest mount point that is a prefix of the folder's real
  path, a later line winning a tie (a later mount on a point hides earlier ones). Windows is asked for the folder's volume.
  Its lock keeps every other open file from reading there, so no code reads a lock file.

"""

import os
import re
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from pathlib import Path

NETWORK = "network"  # what `file_system` calls a network drive of Windows, whose own type (NTFS) is that of the server's disk
MOUNTS = Path("/proc/mounts")  # the mount table of Linux
_OCTAL = re.compile(r"\\([0-7]{3})")  # the escapes of /proc/mounts (a space is \040)
_FIELDS = 3  # device, mount point and type
_MACOS_MOUNT = re.compile(r"^.+? on (/.*) \((\w+)", re.MULTILINE)  # a line of macOS `mount`: device on /point (type, options)
_WAITS = (0.1, 0.2, 0.4, 0.8) if sys.platform == "win32" else ()  # seconds before each further try of `retry`

if sys.platform == "win32":
    import ctypes
    import msvcrt

    _REMOTE = 4  # DRIVE_REMOTE of GetDriveTypeW
    _LONG = 32768  # the longest path of Windows, with its end

    def lock(descriptor: int) -> bool:
        """Take the exclusive lock of the open file, at its start; return False when another open file holds it."""
        try:
            msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
        except PermissionError:
            return False
        return True

    def unlock(descriptor: int) -> None:
        """Release the lock `lock` took."""
        msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)

    def file_system(folder: Path) -> tuple[str, str]:
        """Return the drive a folder lies on and its file system type, `NETWORK` for a network drive, empty when Windows names none."""
        kernel = ctypes.WinDLL("kernel32")
        volume, kind = ctypes.create_unicode_buffer(_LONG), ctypes.create_unicode_buffer(_LONG)
        kernel.GetVolumePathNameW(os.path.realpath(folder), volume, _LONG)
        if kernel.GetDriveTypeW(volume) == _REMOTE:
            return volume.value, NETWORK
        kernel.GetVolumeInformationW(volume, None, 0, None, None, None, kind, _LONG)
        return volume.value, kind.value

else:
    import fcntl

    def lock(descriptor: int) -> bool:
        """Take the exclusive lock of the open file; return False when another open file holds it."""
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        return True

    def unlock(descriptor: int) -> None:
        """Release the lock `lock` took."""
        fcntl.flock(descriptor, fcntl.LOCK_UN)

    def _mounts() -> Iterator[tuple[str, str]]:
        """Yield the mount point and the file system type of every mount, in the order of the system's table."""
        if sys.platform == "darwin":
            yield from _MACOS_MOUNT.findall(subprocess.run(["/sbin/mount"], capture_output=True, text=True, check=True).stdout)
            return
        for line in MOUNTS.read_text(encoding="utf-8").splitlines():
            fields = line.split()
            if len(fields) >= _FIELDS:
                yield _OCTAL.sub(lambda match: chr(int(match[1], 8)), fields[1]), fields[2]

    def file_system(folder: Path) -> tuple[str, str]:
        """Return the mount point a folder lies under and its file system type, both empty when no mount holds it."""
        real, mount, kind = os.path.realpath(folder), "", ""
        for point, found in _mounts():
            if (real == point or real.startswith(point.rstrip("/") + "/")) and len(point) >= len(mount):
                mount, kind = point, found
        return mount, kind


def retry[T](step: Callable[[], T], path: Path) -> T:
    """Run the step on the file, a read, a rename or a link, and return its value; on Windows wait up to 1.5 s for a program that has it open.

    Raises
    ------
    PermissionError
        On Windows when the file is still open in another program, naming it; elsewhere the system's own error.

    """
    for wait in _WAITS:
        try:
            return step()
        except PermissionError:
            time.sleep(wait)
    try:
        return step()
    except PermissionError as error:
        if not _WAITS:
            raise
        msg = f"{path} is open in another program, such as Excel, PowerPoint or a PDF viewer; close it there and run the command again"
        raise PermissionError(msg) from error
