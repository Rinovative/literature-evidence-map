"""Tests of the locks of permanent lock files and of the supported file system check.

Responsibilities:
  - Check `hold`: it creates the lock file, yields its status and holds the lock until the block ends, leaving the file;
    a lock another process holds, and a second `hold` of the file in this process, refuse with `LockError` (a
    RuntimeError) naming the path and the holder's description; opening and closing the file through another
    descriptor, under its name and a hard link, keeps the lock; any other lock error propagates; a symbolic link
    (dangling or not), a folder or a FIFO at the lock path refuses with `LockError`, and nothing is created through a link
  - Check `hold_project`: it holds the project lock like `hold`; a regular file at the slot (a half write, or a hard link
    of a published file) is removed by name only, a folder or symbolic link there refuses and stays, and a hold that
    another process's lock refuses leaves the slot alone
  - Check the shared folder's name (`common.paths.shared`) for `.` and a linked project folder, and that `hold_project`
    refuses a project without that folder before it creates a lock
  - Check `enclosing_project`: the nearest folder holding `records/project.yaml` of a path, through a symlinked parent, else None
  - Check `temporary_folder`: the process temporary folder as `tempfile` gives it (TMPDIR), refused with `LockError` when
    it resolves into a project folder, through a symbolic link too; a set `TMPDIR`, `TEMP` or `TMP` inside a project
    refuses before `tempfile`, its folder not chosen yet, writes its probe file there
  - Check that `require_supported` refuses a file system outside `SUPPORTED_TYPES` with `LockError`, naming folder, type and mount
  - Offer `held`, a lock held by another process, to the tests of the lock's callers

Design principles:
  - Another process holds or probes the lock, as a concurrent writer would, so a probe opens no descriptor of the file
    in the process under test; it locks through `common_system.lock`, the lock of the machine that runs the test

This module does NOT:
  - Test the callers' use of the project lock (test_sources_import and the tests of the other writers)
"""

import contextlib
import errno
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

from literature_evidence_map.common import common_locks as locks
from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.common import common_system as system

_LOCK = "run.lock"  # the name of a lock file of the `hold` tests
_ROOT = Path(__file__).resolve().parents[1]  # the other process imports the package from here
_LOCKING = "import os, sys; from literature_evidence_map.common import common_system as system; "
_HOLD = _LOCKING + "assert system.lock(os.open(sys.argv[1], os.O_RDWR | os.O_CREAT)); print('locked', flush=True); sys.stdin.read()"
_PROBE = _LOCKING + "sys.exit(not system.lock(os.open(sys.argv[1], os.O_RDWR)))"


@contextlib.contextmanager
def held(path: Path) -> Iterator[None]:
    """Hold the lock of a file in another process while the block runs."""
    argv = [sys.executable, "-c", _HOLD, str(path)]
    holder = subprocess.Popen(argv, cwd=_ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)  # noqa: S603 - the test's own interpreter and code
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        yield
    finally:
        assert holder.stdin is not None
        holder.stdin.close()
        holder.wait(timeout=30)


def _lockable(path: Path) -> bool:
    """Return whether another process can take the lock of the file right now."""
    return subprocess.run([sys.executable, "-c", _PROBE, str(path)], cwd=_ROOT, check=False, capture_output=True).returncode == 0  # noqa: S603 - the test's own interpreter and code


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """Return a project folder: its `records/` with `project.yaml`, where its lock and write slot lie."""
    (tmp_path / paths.RECORDS).mkdir()
    (tmp_path / paths.PROJECT_FILE).write_text("name: demo\n", encoding="utf-8")  # the marker only: no hold loads it
    paths.shared(tmp_path).mkdir()
    return tmp_path


def test_the_shared_folder_has_the_real_name_of_the_project_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    project, link = tmp_path / "birds", tmp_path / "link"
    project.mkdir()
    link.symlink_to(project, target_is_directory=True)
    monkeypatch.chdir(project)
    assert (paths.shared(Path()), paths.shared(link)) == (Path("birds"), link / "birds")


def test_hold_project_refuses_a_project_without_its_shared_folder_and_creates_no_lock(folder: Path) -> None:
    paths.shared(folder).rmdir()
    (folder / paths.PDFS).mkdir()  # where version 0.3.0 had them
    message = r"has no folder .* when the project folder was renamed; a project of version 0\.3\.0"
    with pytest.raises(ValueError, match=message), locks.hold_project(folder, "a test"):
        pytest.fail("the layout check must refuse before the block")
    assert not (folder / paths.LOCK).exists()


def test_hold_creates_the_lock_file_and_holds_its_lock_until_the_block_ends(tmp_path: Path) -> None:
    path = tmp_path / _LOCK
    with locks.hold(path, "a test") as status:
        assert os.path.samestat(status, path.stat())
        assert not _lockable(path)
    assert (_lockable(path), path.read_bytes()) == (True, b"")  # released, and the file stays


def test_hold_refuses_a_lock_another_process_holds(tmp_path: Path) -> None:
    path = tmp_path / _LOCK
    with held(path), pytest.raises(locks.LockError, match=r"run\.lock is held: another import runs"), locks.hold(path, "another import runs"):
        pass


def test_hold_refuses_a_second_hold_of_the_file_in_this_process(tmp_path: Path) -> None:
    path = tmp_path / _LOCK
    with locks.hold(path, "a test"):
        with pytest.raises(locks.LockError, match=r"run\.lock is held: a nested import"), locks.hold(path, "a nested import"):
            pass
        assert not _lockable(path)  # closing the refused hold's descriptor kept the first one


def test_hold_keeps_the_lock_while_another_descriptor_of_the_file_opens_and_closes(tmp_path: Path) -> None:
    path, alias = tmp_path / _LOCK, tmp_path / "input.pdf"
    with locks.hold(path, "a test"):
        os.link(path, alias)
        for other in (path, alias):  # the file itself and a hard link of it, as an input path of a holder could name it
            other.open("rb").close()  # not read: Windows lets nobody else read the locked byte
        assert not _lockable(path)


_FIFO = pytest.param("fifo", marks=pytest.mark.skipif(sys.platform == "win32", reason="Windows has no FIFO"))


@pytest.mark.parametrize("kind", ["dangling-link", "link-to-a-file", "folder", _FIFO])
def test_hold_refuses_a_lock_path_that_is_a_symbolic_link_or_no_regular_file_and_creates_nothing_through_it(tmp_path: Path, kind: str) -> None:
    path, target = tmp_path / "run" / ".apply.lock", tmp_path / "other" / "works" / "stray"  # a link there leads into another project
    path.parent.mkdir()
    target.parent.mkdir(parents=True)
    if kind == "link-to-a-file":
        target.write_bytes(b"")
    {
        "dangling-link": lambda: path.symlink_to(target),
        "link-to-a-file": lambda: path.symlink_to(target),
        "folder": path.mkdir,
        "fifo": lambda: os.mkfifo(path),
    }[kind]()
    with pytest.raises(locks.LockError, match="no regular file"), locks.hold(path, "a test"):
        pytest.fail("the lock file check must refuse before the block")
    assert (os.path.lexists(path), target.exists()) == (True, kind == "link-to-a-file")


def test_hold_passes_any_other_lock_error_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_locks(_descriptor: int) -> bool:
        raise OSError(errno.ENOLCK, "no locks available")

    monkeypatch.setattr(system, "lock", no_locks)
    with pytest.raises(OSError, match="no locks available") as caught, locks.hold(tmp_path / "lock", "a test"):
        pass
    assert caught.value.errno == errno.ENOLCK


def test_hold_project_holds_the_project_lock(folder: Path) -> None:
    with locks.hold_project(folder, "a test") as status:
        assert os.path.samestat(status, (folder / paths.LOCK).stat())
        assert not _lockable(folder / paths.LOCK)
    assert _lockable(folder / paths.LOCK)


@pytest.mark.parametrize("kind", ["file", "hard-link", "folder", "link"])
def test_hold_project_clears_a_regular_file_at_the_slot_and_refuses_any_other_entry(folder: Path, kind: str) -> None:
    slot, published = folder / paths.SLOT, folder / "published.yaml"
    published.write_text("committed", encoding="utf-8")
    {
        "file": lambda: slot.write_text("half", encoding="utf-8"),
        "hard-link": lambda: os.link(published, slot),  # what a kill right after a no-clobber link leaves
        "folder": slot.mkdir,
        "link": lambda: slot.symlink_to(published),
    }[kind]()
    if kind in {"folder", "link"}:
        with pytest.raises(locks.LockError, match="no regular file"), locks.hold_project(folder, "a test"):
            pytest.fail("the slot check must refuse before the block")
        assert (os.path.lexists(slot), _lockable(folder / paths.LOCK)) == (True, True)
    else:
        with locks.hold_project(folder, "a test"):
            assert not os.path.lexists(slot)
    assert published.read_text(encoding="utf-8") == "committed"  # only the slot's name goes


def test_a_refused_hold_project_leaves_the_slot_of_the_holder(folder: Path) -> None:
    slot = folder / paths.SLOT
    slot.write_text("being written by the holder", encoding="utf-8")
    with held(folder / paths.LOCK), pytest.raises(locks.LockError, match="is held"), locks.hold_project(folder, "a second writer"):
        pass
    assert slot.read_text(encoding="utf-8") == "being written by the holder"


@pytest.mark.parametrize("inside", [False, True], ids=["outside", "inside-through-a-link"])
def test_temporary_folder_is_the_process_temporary_folder_unless_it_resolves_into_a_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, inside: bool
) -> None:
    project = tmp_path / "project"
    (project / paths.WORKS).mkdir(parents=True)
    (project / paths.PROJECT_FILE).write_text("name: demo\n", encoding="utf-8")
    (tmp_path / "scratch").mkdir()
    (tmp_path / "tmp").symlink_to(project / paths.WORKS if inside else tmp_path / "scratch", target_is_directory=True)
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path / "tmp"))  # what TMPDIR sets
    if inside:
        with pytest.raises(locks.LockError, match="inside the project folder"):
            locks.temporary_folder()
    else:
        assert locks.temporary_folder() == tmp_path / "tmp"


@pytest.mark.parametrize("name", ["TMPDIR", "TEMP", "TMP"])
def test_temporary_folder_refuses_a_variable_inside_a_project_before_tempfile_writes_its_probe_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    project = tmp_path / "project"
    (project / paths.WORKS).mkdir(parents=True)
    (project / paths.PROJECT_FILE).write_text("name: demo\n", encoding="utf-8")
    for variable in ("TMPDIR", "TEMP", "TMP"):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setenv(name, str(project / paths.WORKS))  # a program the writer starts inherits it too
    monkeypatch.setattr(tempfile, "tempdir", None)  # not chosen yet: the first call writes a probe file into a candidate
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(os, "unlink", lambda _path: None)  # as a kill right after the probe's write leaves it
        with pytest.raises(locks.LockError, match="inside the project folder"):
            locks.temporary_folder()
    assert list((project / paths.WORKS).iterdir()) == []


def test_enclosing_project_finds_the_nearest_project_folder_through_symbolic_links(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / paths.OUTPUTS).mkdir(parents=True)
    (project / paths.RECORDS).mkdir()
    (project / paths.PROJECT_FILE).write_text("name: demo\n", encoding="utf-8")
    (tmp_path / "link").symlink_to(project / paths.OUTPUTS, target_is_directory=True)
    found = [locks.enclosing_project(path) for path in (project, project / paths.OUTPUTS / "new.xlsx", tmp_path / "link" / "new.xlsx", tmp_path)]
    assert found == [project.resolve(), project.resolve(), project.resolve(), None]


def test_require_supported_names_the_folder_the_type_and_the_mount_of_a_refused_file_system(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(system, "file_system", lambda _folder: ("/export", "nfs4"))
    with pytest.raises(
        locks.LockError, match=re.escape(f"{tmp_path} lies on nfs4 file system at /export; a project lies on a disk of this computer")
    ):
        locks.require_supported(tmp_path)
