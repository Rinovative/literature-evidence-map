"""Locks of permanent lock files (`common_system.lock`) and the check for a supported file system they rely on.

Responsibilities:
  - Hold the exclusive lock of a permanent lock file through a descriptor of its own for a block and yield
    the file's status (`hold`); a lock another holder has, in this process or another, refuses
  - Refuse a folder on no file system of `SUPPORTED_TYPES` (`require_supported`), where the locks are known to exclude every
    other writer
  - Hold the project lock file `paths.LOCK`, the mutex of every writer of a project folder (`hold_project`), after
    `paths.require_records` refused a folder that is no project folder of this version (the layout of version 0.1.0, a
    `records/` that is a symbolic link, no `records/project.yaml`), so no lock file is created and no slot cleared there
  - Clear what a killed holder left at the project's one reserved temporary file `paths.SLOT`, through which every live
    write into the project is staged under its lock (`clear_slot`), which `hold_project` does before its holder loads or writes
  - Find the project folder a path resolves into (`enclosing_project`: the nearest folder holding `paths.PROJECT_FILE`)
    and refuse a run folder, cache or new project's parent that lies inside any project (`require_outside`), the one
    check of the writers that hold no project's lock; the process's temporary folder passes the same check before a
    writer stages scratch there or starts a program that inherits `TMPDIR` (`temporary_folder`), and so does each set
    `TMPDIR`, `TEMP` and `TMP` before `tempfile` probes one

Design principles:
  - A lock file is created once and never deleted or renamed, so every holder locks the same file; a symbolic link in
    its place is refused, so no lock path creates or locks a file elsewhere
  - The lock belongs to the open file description of `hold`'s descriptor, not to the process: it excludes every other
    holder, a nested `hold` or another thread of the same process included, and closing any other descriptor of the
    file, under its own name or a link, keeps it; the descriptor is not inheritable, so no program a holder starts
    keeps the lock
  - Fail closed: a held lock, a lock path that is no regular file, a file system type outside `SUPPORTED_TYPES` and a
    folder of `require_outside` inside a project refuse with `LockError` (a RuntimeError, so a caller can report exactly
    these refusals in one line); any other error of the lock call propagates; an entry at
    `paths.SLOT` that is no regular file (a symbolic link, a folder) refuses the same way and stays
  - One slot per project suffices: its writes run one at a time under the lock, and each removes its slot again; after
    a link the slot may share the published file's inode, so the cleanup only unlinks the slot's name

This module does NOT:
  - Wait for a lock or break a stale one
  - Check that a writer holds the lock: the low-level writers (`project_store.write_record`, the candidate ledger) stay
    caller-locked
  - Remove any other leftover of a project: a stray file in `records/works/`, `records/candidates/`, `records/resources/` or
    `records/taxonomy/` is still refused by the loaders

"""

import contextlib
import os
import stat
import tempfile
from collections.abc import Iterator
from pathlib import Path

from . import common_paths as paths
from . import common_system as system

# File systems whose locks are reliable: the local ones of Linux, those of macOS and those of Windows; any other type refuses. A
# network drive reports the type of its share: on Windows NTFS or ReFS, whose server holds the locks of all its computers, on
# Linux and macOS a type of its own (nfs4, cifs, smbfs), whose locks may hold on one computer only.
SUPPORTED_TYPES = frozenset({"zfs", "ext4", "xfs", "btrfs", "tmpfs", "apfs", "hfs", "NTFS", "ReFS"})


class LockError(RuntimeError):
    """A lock the caller cannot take: held, no regular file, in a folder whose locks are not relied on, or inside a project it does not lock."""


def require_supported(folder: Path) -> None:
    """Refuse a folder that lies on no file system of `SUPPORTED_TYPES`.

    Raises
    ------
    LockError
        If the type of its file system (`common_system.file_system`) is outside `SUPPORTED_TYPES` or unknown.

    """
    mount, kind = system.file_system(folder)
    if kind not in SUPPORTED_TYPES:
        allowed = ", ".join(sorted(SUPPORTED_TYPES, key=str.casefold))
        places = "a disk of this computer or, on Windows, a network drive"
        msg = f"{folder} lies on {kind or 'no known'} file system at {mount or '?'}; a project lies on {places} ({allowed})"
        raise LockError(msg)


def enclosing_project(path: Path) -> Path | None:
    """Return the nearest folder at or above the path's real path (symlinked parents resolved) that holds `paths.PROJECT_FILE`, else None."""
    real = Path(os.path.realpath(path))
    return next((folder for folder in (real, *real.parents) if (folder / paths.PROJECT_FILE).is_file()), None)


def require_outside(*folders: Path) -> None:
    """Refuse a folder that resolves into a project folder (`enclosing_project`): a run folder, a cache or a new project's parent.

    Their writers hold no project's lock, so each calls this before it creates any folder, lock or file there.

    Raises
    ------
    LockError
        If a folder lies inside a project folder; the message names it and the project.

    """
    for folder in folders:
        if (project := enclosing_project(folder)) is not None:
            msg = f"{folder} lies inside the project folder {project}; run folders, caches and new project folders lie outside every project"
            raise LockError(msg)


def temporary_folder() -> Path:
    """Return the process's temporary folder (`tempfile.gettempdir()`, `TMPDIR` first) once `require_outside` passes it.

    Every writer that stages a scratch file there, or starts a program that inherits `TMPDIR`, calls it first. Each set
    (non-empty) `TMPDIR`, `TEMP` and `TMP` passes `require_outside` before `tempfile.gettempdir()` is called: its first
    call writes a probe file into the first usable one, and a program the writer starts inherits all three unchanged.

    Raises
    ------
    LockError
        If the folder of a set variable or the folder `tempfile` returns lies inside a project folder (`require_outside`).

    """
    require_outside(*(Path(value) for name in ("TMPDIR", "TEMP", "TMP") if (value := os.environ.get(name))))  # empty: unused, as in tempfile
    folder = Path(tempfile.gettempdir())
    require_outside(folder)
    return folder


def clear_slot(project: Path) -> None:
    """Remove the regular file a killed writer left at the project's `paths.SLOT`; call it under the project lock, before any load or write.

    Raises
    ------
    LockError
        If the entry at the slot is no regular file (a symbolic link, a folder or another kind); it stays.

    """
    slot = project / paths.SLOT
    try:
        found = os.lstat(slot)
    except FileNotFoundError:
        return
    if not stat.S_ISREG(found.st_mode):
        msg = f"{slot} is no regular file; the project's write slot holds only what a killed write left: remove that entry by hand"
        raise LockError(msg)
    slot.unlink()  # only the name: after a link it may share the published file's inode


@contextlib.contextmanager
def hold(path: Path, held: str) -> Iterator[os.stat_result]:
    """Hold the exclusive lock of a permanent lock file through a descriptor of its own and yield its status; a held one refuses.

    Parameters
    ----------
    path : Path
        The lock file; it is created (mode 0644) when missing and never removed.
    held : str
        What a held lock means, for the refusal (for example "another import runs on the project").

    Raises
    ------
    LockError
        If another holder has the lock, another `hold` of this process included; the message names the path and `held`.
        Also if the entry at the path is no regular file: a symbolic link (dangling or not, nothing is created through
        it), a folder, a FIFO or a socket.
    OSError
        If the file cannot be opened or the lock call fails otherwise.

    """
    if path.is_symlink() or (path.exists() and not path.is_file()):
        msg = f"{path} is no regular file; a lock file is created and held only as one"
        raise LockError(msg)
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)  # created once, never removed; not inheritable
    try:
        if not system.lock(descriptor):
            msg = f"{path} is held: {held}"
            raise LockError(msg)
        try:
            yield os.fstat(descriptor)
        finally:
            system.unlock(descriptor)
    finally:
        os.close(descriptor)


@contextlib.contextmanager
def hold_project(project: Path, held: str) -> Iterator[os.stat_result]:
    """Hold the project lock for a writer of the project folder and clear the slot.

    Parameters
    ----------
    project : Path
        The project folder.
    held : str
        What a held lock means, for the refusal.

    Raises
    ------
    ValueError
        If the folder has the layout of version 0.1.0 or its `paths.RECORDS` is a symbolic link (`paths.require_records`);
        before anything is created.
    FileNotFoundError
        If `paths.PROJECT_FILE` is no file, so the folder is no project folder (`paths.require_records`); before anything
        is created.
    LockError
        If the lock is held (as `hold`) or the entry at `paths.SLOT` is no regular file (`clear_slot`).

    """
    paths.require_records(project)
    with hold(project / paths.LOCK, held) as status:
        clear_slot(project)
        yield status
