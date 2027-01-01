"""What differs between Linux, macOS and Windows: file locks, the file system of a folder, files other programs hold open.

Responsibilities:
  - Take and release the exclusive lock of an open file without waiting (`lock`, `unlock`): `flock` on Linux and macOS, the
    lock of the file's first byte on Windows
  - Name the file system a folder lies on and where it is mounted (`file_system`)
  - Give a file a new name that must not exist yet (`name_new`), on Windows and macOS without a hard link, which a folder
    that OneDrive or iCloud syncs may refuse
  - Read or rename a file that another program may have open (`retry`): Windows can refuse that, so the call waits a
    moment for a virus scanner or an indexer and then names the file to close, or the path that is too long
  - Count the part of a path that uses up the characters Windows opens (`above`)

Design principles:
  - The callers are the same code on all three systems
  - Both locks belong to the open file, not to the process: a second open file of the same process is refused as well

This module does NOT:
  - Decide which file systems are good enough or what a held lock means (`common_locks`)

Notes:
  Linux reads the mount table `MOUNTS` (`/proc/mounts`; tests point it at a file of their own), whose octal escapes (a
  backslash and three octal digits, as for a space) are decoded and whose lines with fewer than three fields are skipped;
  macOS prints its own with `mount`. The mount of a folder is the longest mount point that is a prefix of the folder's real
  path, a later line winning a tie (a later mount on a point hides earlier ones). Windows is asked for the folder's volume;
  on a network drive the server answers, with the type it gives its share. The lock of Windows keeps every other open file
  from reading there, on a network drive those of other computers too, so no code reads a lock file.

"""

import ctypes
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable, Iterator
from pathlib import Path

MOUNTS = Path("/proc/mounts")  # the mount table of Linux
_OCTAL = re.compile(r"\\([0-7]{3})")  # the escapes of /proc/mounts (a space is \040)
_FIELDS = 3  # device, mount point and type
_MACOS_MOUNT = re.compile(r"^.+? on (/.*) \((\w+)", re.MULTILINE)  # a line of macOS `mount`: device on /point (type, options)
LONGEST_PATH = 259  # characters of the longest path Windows and Office open
_WAITS = (0.1, 0.2, 0.4, 0.8) if sys.platform == "win32" else ()  # seconds before each further try of `retry`

if sys.platform == "win32":
    import msvcrt

    _LONG = 32768  # a buffer for any path of Windows, with its end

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
        """Return the drive or network share a folder lies on and its file system type, empty when Windows names none."""
        kernel = ctypes.WinDLL("kernel32")
        volume, kind = ctypes.create_unicode_buffer(_LONG), ctypes.create_unicode_buffer(_LONG)
        kernel.GetVolumePathNameW(os.path.realpath(folder), volume, _LONG)
        kernel.GetVolumeInformationW(volume, None, 0, None, None, None, kind, _LONG)
        return volume.value, kind.value

    def name_new(source: str | Path, target: Path) -> None:
        """Move the file to the new name; `FileExistsError` when that exists."""
        os.rename(source, target)  # noqa: PTH104 - of Windows, which refuses an existing name

    def above(folder: Path) -> int:
        """Return the characters of the folder's real path before its own name, which count against `LONGEST_PATH`."""
        real = folder.resolve()
        return len(str(real)) - len(real.name)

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

    if sys.platform == "darwin":
        _LIBC, _RENAME_EXCL = ctypes.CDLL(None, use_errno=True), 0x4  # the flag of renamex_np that refuses an existing name

        def name_new(source: str | Path, target: Path) -> None:
            """Move the file to the new name; `FileExistsError` when that exists."""
            if _LIBC.renamex_np(os.fsencode(source), os.fsencode(target), _RENAME_EXCL):
                number = ctypes.get_errno()
                raise OSError(number, os.strerror(number), str(source), None, str(target))

    else:

        def name_new(source: str | Path, target: Path) -> None:
            """Give the file the new name beside its own, which the caller removes or replaces; `FileExistsError` when the new one exists."""
            os.link(source, target)

    def above(folder: Path) -> int:  # noqa: ARG001 - the signature of Windows
        """Return 0: a path of this system has no length to save."""
        return 0


def retry[T](step: Callable[[], T], path: Path, target: Path | None = None) -> T:
    """Run the step on the file, a read or a rename, and return its value; on Windows wait up to 1.5 s for a program that has it open.

    The `target` is where a rename moves the file, when that is not the path itself.

    Raises
    ------
    PermissionError
        On Windows when the access stays denied, mostly by a program that has the file open, naming it; elsewhere the
        system's own error.
    FileNotFoundError
        On Windows when the target, else the path, is longer than it opens (`LONGEST_PATH`), saying so; else the system's
        own error.

    """
    waits = iter(_WAITS)
    while True:
        try:
            return step()
        except FileNotFoundError as error:
            aim = target or path
            if not _WAITS or (length := len(str(aim.absolute()))) <= LONGEST_PATH:
                raise
            msg = f"{aim} has {length} characters, and Windows opens at most {LONGEST_PATH}; move the projects to a folder with a shorter path"
            raise FileNotFoundError(msg) from error
        except PermissionError as error:
            if not _WAITS:
                raise
            if (wait := next(waits, None)) is None:
                msg = (
                    f"Windows denies access to {path}, mostly because another program such as Excel, PowerPoint or a PDF viewer has it open; "
                    "close it there, wait a few seconds and run the command again, or check the rights to its folder"
                )
                raise PermissionError(msg) from error
        time.sleep(wait)
