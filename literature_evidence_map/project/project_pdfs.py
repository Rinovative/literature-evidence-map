"""Where a project's PDFs lie: the one lookup by file name, and their filing into the section folders of `pdfs/`.

Responsibilities:
  - Find every regular file below the project's `pdfs/` (`common.paths.pdfs`) and `LEFT_OUT` by its file name (`pdf_files`), the one way
    every reader and writer finds a filed PDF
  - Move each work's PDF into the folder the sorting gives it (`project_sorting.pdf_folder`), that of an excluded work out of
    the folder that is passed on into `LEFT_OUT`, and remove the folders left empty (`file_pdfs`)
  - Tell a writer before its first write whether the filing of the project its records will give would refuse, with
    the new PDFs it writes to `pdfs/<name>` (`filing_problem`); one plan of the moves and their blocked targets
    serves this check and the filing

Design principles:
  - A PDF name is unique in the project (the key rule), so a name found twice refuses the lookup
  - Symbolic links are never followed, moved or removed: a linked folder is not entered, a linked file not listed, and a
    target whose path holds a link or a non-folder refuses the filing
  - All or nothing before the first move: every move is planned and every target checked before anything is moved; a
    move is a rename on the same file system, the folders it touches are synced after it
  - Idempotent: a second run on the same project moves nothing; files of no work and records without a file stay as
    they are, and nothing outside the two folders is moved or removed

This module does NOT:
  - Hold the project lock (every caller holds it), write or name PDFs, or decide the folders (`project_sorting`)
"""

import functools
import itertools
import os
from collections.abc import Mapping, Sequence
from pathlib import Path

from literature_evidence_map import common

from . import project_sorting as sorting
from . import project_store as store

_REFUSAL = "the PDFs cannot be filed, these paths hold an entry or lead through a link or a file: {}"


def _relative(folder: Path, path: Path) -> str:
    return path.relative_to(folder).as_posix()


def _roots(folder: Path) -> tuple[Path, Path]:
    """Return the two folders filed PDFs lie below: the one that is passed on and the one of the excluded works."""
    return common.paths.pdfs(folder), folder / common.paths.LEFT_OUT


def pdf_files(folder: Path) -> dict[str, Path]:
    """Return every regular file below the project's `pdfs/` and `LEFT_OUT` by its file name; `{}` without both.

    Folders are walked in sorted order without entering a symbolically linked one; a linked file is skipped.

    Raises
    ------
    ValueError
        When two files share a name; the message names both paths relative to the project.

    """
    found: dict[str, Path] = {}
    for current, folders, names in itertools.chain.from_iterable(map(os.walk, _roots(folder))):  # never follows a linked folder
        folders.sort()
        for name in sorted(names):
            path = Path(current) / name
            if path.is_symlink() or not path.is_file():
                continue
            if name in found:
                msg = f"two filed PDFs share the name {name}: {_relative(folder, found[name])} and {_relative(folder, path)}"
                raise ValueError(msg)
            found[name] = path
    return found


def _blocked(folder: Path, target: Path) -> bool:
    """Return whether a move to the target would overwrite an entry or pass through a link or a non-folder."""
    if os.path.lexists(target):
        return True
    root = next(root for root in _roots(folder) if target.is_relative_to(root))
    way = [root / part for part in target.parent.relative_to(root).parents] + [target.parent]  # the folders from the root on
    return any(os.path.lexists(path) and (path.is_symlink() or not path.is_dir()) for path in way)


def _plan(folder: Path, project: store.Project, files: Mapping[str, Path]) -> tuple[list[tuple[Path, Path]], list[str]]:
    """Return the moves that file the works' PDFs found in `files` into their folders, and the blocked targets relative to the folder."""
    root, left_out = _roots(folder)
    excluded = {exclusion.id for exclusion in project.exclusions}
    moves: list[tuple[Path, Path]] = []
    for key, work in project.works.items():
        pdf = work.metadata.pdf
        if pdf is not None and (source := files.get(pdf.name)) is not None:
            target = (left_out if key in excluded else root / sorting.pdf_folder(project, work)) / pdf.name
            if source != target:
                moves.append((source, target))
    return moves, [_relative(folder, target) for _, target in moves if _blocked(folder, target)]


def filing_problem(folder: Path, project: store.Project, written: Sequence[str] = ()) -> str | None:
    """Return the refusal of the filing (`file_pdfs`) of a projected project, once new PDFs of these names lie in `pdfs/<name>`.

    The writer that plans those PDFs and records calls it before its first write, with the project its records will
    give. A new PDF's own place `pdfs/<name>` counts as a target too. None when nothing blocks.

    Raises
    ------
    ValueError
        When two filed PDFs share a name (`pdf_files`).

    """
    root = common.paths.pdfs(folder)
    new = {name: root / name for name in written}
    _, blocked = _plan(folder, project, {**pdf_files(folder), **new})
    blocked = [_relative(folder, path) for path in new.values() if _blocked(folder, path)] + blocked
    return _REFUSAL.format(", ".join(blocked)) if blocked else None


def file_pdfs(folder: Path, project: store.Project) -> int:
    """Move each work's PDF into its folder (module Responsibilities) and remove the emptied folders.

    Parameters
    ----------
    folder : Path
        The project folder; the caller holds its lock.
    project : store.Project
        The project as loaded from that folder, whose records decide the folders.

    Returns
    -------
    int
        The number of files moved.

    Raises
    ------
    ValueError
        When two filed PDFs share a name (`pdf_files`); nothing is moved.
    FileExistsError
        When a target path holds an entry, or a folder on its way is a link or no folder; nothing is moved.

    """
    root = common.paths.pdfs(folder)  # stays, also empty
    moves, blocked = _plan(folder, project, pdf_files(folder))
    if blocked:
        raise FileExistsError(_REFUSAL.format(", ".join(blocked)))
    common.files.ensure_folders(*dict.fromkeys(target.parent for _, target in moves))
    for source, target in moves:
        common.system.retry(functools.partial(source.rename, target), source, target)
    for touched in dict.fromkeys(path.parent for move in moves for path in move):
        common.files.sync_folder(touched)
    for current, _, _ in itertools.chain.from_iterable(
        os.walk(base, topdown=False) for base in _roots(folder)
    ):  # bottom-up, so a folder emptied by its children's removal goes too
        path = Path(current)
        if path != root and not any(path.iterdir()):
            path.rmdir()
            common.files.sync_folder(path.parent)
    return len(moves)
