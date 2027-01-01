"""Tests of what differs between the systems: the file system of a folder, new names, and the steps on a file held open.

Responsibilities:
  - Check `file_system` on Linux mount tables and for a temporary folder of this machine, and the pattern of macOS `mount`
  - Check that `name_new` gives a file its new name and leaves an existing file of that name alone
  - Check the further tries of `retry` and the errors it raises: a step that never succeeds, a path too long for Windows

Design principles:
  - `_FILE_SYSTEM` and `_ABOVE` are kept at import, since the fixture of `conftest` replaces both functions in every test

This module does NOT:
  - Test the locks or the refusal of a file system (test_common_locks)
"""

import contextlib
import os
import re
import sys
from pathlib import Path

import pytest

from literature_evidence_map.common import common_locks as locks
from literature_evidence_map.common import common_system as system

_FILE_SYSTEM, _ABOVE = system.file_system, system.above


@pytest.mark.skipif(sys.platform != "linux", reason="only Linux reads a mount table")
@pytest.mark.parametrize(
    ("table", "found"),
    [
        ("rootfs / ext4 rw 0 0", ("/", "ext4")),
        ("rootfs / ext4 rw 0 0\npool {folder} zfs rw 0 0\nserver:/share {folder} nfs4 rw 0 0", ("{folder}", "nfs4")),
        ("server:/share / nfs4 rw 0 0\na-short-line\npool {folder} zfs rw 0 0", ("{folder}", "zfs")),
        ("pool /elsewhere zfs rw 0 0", ("", "")),
    ],
    ids=["local", "remote-on-local", "local-on-remote", "no-mount"],
)
def test_file_system_takes_the_longest_mount_point_of_the_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, table: str, found: tuple[str, str]
) -> None:
    folder = tmp_path / "a b"  # the table writes its space as the escape \040
    folder.mkdir()
    real = os.path.realpath(folder)
    mounts = tmp_path / "mounts"
    mounts.write_text(table.format(folder=real.replace(" ", "\\040")) + "\n", encoding="utf-8")
    monkeypatch.setattr(system, "MOUNTS", mounts)
    assert _FILE_SYSTEM(folder) == (found[0].format(folder=real), found[1])


def test_a_line_of_macos_mount_gives_its_point_and_type() -> None:
    printed = (
        "/dev/disk3s1s1 on / (apfs, sealed, local, read-only, journaled)\n"
        "/dev/disk5s1 on /Volumes/My Disk (apfs, local, journaled)\n"
        "//kim@server/share on /Volumes/share (smbfs, nodev, nosuid, mounted by kim)\n"
    )
    assert system._MACOS_MOUNT.findall(printed) == [("/", "apfs"), ("/Volumes/My Disk", "apfs"), ("/Volumes/share", "smbfs")]


def test_name_new_never_takes_the_name_of_an_existing_file(tmp_path: Path) -> None:
    source, target, taken = tmp_path / "Prüfung.tmp", tmp_path / "Zürich.pdf", tmp_path / "taken.pdf"
    source.write_text("new", encoding="utf-8")
    taken.write_text("old", encoding="utf-8")
    with pytest.raises(FileExistsError):
        system.name_new(source, taken)
    system.name_new(str(source), target)
    assert (target.read_text(encoding="utf-8"), taken.read_text(encoding="utf-8")) == ("new", "old")


def test_the_temporary_folder_of_this_machine_lies_on_a_supported_file_system(tmp_path: Path) -> None:
    mount, kind = _FILE_SYSTEM(tmp_path)
    if kind in {"nfs4", "nfs", "overlay"}:
        pytest.skip(f"the temporary folder lies on {kind} at {mount}, as on some clusters and containers")
    assert kind in locks.SUPPORTED_TYPES


@pytest.mark.parametrize(
    ("waits", "failures", "error"),
    [((0, 0), 2, None), ((0, 0), 9, "{path}, mostly because another program .* has it open"), ((), 9, "^held$")],
    ids=["further-try", "named", "own-error"],
)
def test_retry_runs_the_step_again_after_a_permission_error_and_raises_when_it_never_succeeds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: tuple[int, ...], failures: int, error: str | None
) -> None:
    monkeypatch.setattr(system, "_WAITS", waits)
    path, calls = tmp_path / "file.xlsx", list[None]()

    def step() -> None:
        calls.append(None)
        if len(calls) <= failures:  # as on a file another program has open
            msg = "held"
            raise PermissionError(msg)

    refused = contextlib.nullcontext() if error is None else pytest.raises(PermissionError, match=error.format(path=re.escape(str(path))))
    with refused:
        system.retry(step, path)
    assert len(calls) == len(waits) + 1


@pytest.mark.parametrize(
    ("waits", "length", "error"),
    [((0,), 260, "has 260 characters, and Windows opens at most 259"), ((0,), 259, "^missing$"), ((), 260, "^missing$")],
    ids=["too-long", "missing", "other-system"],
)
def test_retry_names_a_path_too_long_for_windows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: tuple[int, ...], length: int, error: str
) -> None:
    monkeypatch.setattr(system, "_WAITS", waits)
    path = tmp_path / ("f" * (length - len(str(tmp_path)) - 1))

    def step() -> None:
        msg = "missing"
        raise FileNotFoundError(msg)

    with pytest.raises(FileNotFoundError, match=error):
        system.retry(step, tmp_path, path)


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows limits a path")
def test_above_counts_the_path_before_the_folders_name(tmp_path: Path) -> None:
    assert _ABOVE(tmp_path / "Probe") == len(str(tmp_path.resolve())) + 1
