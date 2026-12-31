"""Names of the entries of a literature project folder: the one place that spells them (REFERENCE.md section 2).

Responsibilities:
  - Name the folder that is passed on (`shared`: the folder in the project folder that has its name) with `outputs` and `pdfs`,
    the user's `INBOX` with `ZOTERO`, and `RECORDS`, the one folder that holds everything the tool and the agent keep: the
    settings `PROJECT_FILE`, `TAXONOMY`, `WORKS`, `RESOURCES`, `CANDIDATES`, `EXCLUSIONS_FILE`, `READING`,
    `CONNECTIONS`, `TRANSLATIONS`, `FETCHED`, `LEFT_OUT`, `REPORTS`, `BUILD_STATE`, the optional `ARCHITECTURE_FILE` with `ARCHITECTURE`, the
    project's lock file `LOCK` and write slot `SLOT`, and the `WRITE_FOLDERS` the commands write into
  - Refuse a folder that is no project folder of this version (`require_records`: the layout of version 0.1.0, a
    `RECORDS` that is a symbolic link, no `PROJECT_FILE`, no shared folder), which every reader and writer of a project
    calls before it locks or reads anything

Design principles:
  - Every name is a path relative to the project folder, so a message names the path the user finds, written with `/` on
    every system; no other module spells a project path literally
  - A project has one name, the project folder's: the shared folder and the outputs carry it, so a passed-on folder says
    what it is; a project folder renamed without its shared folder is refused, not given a second, empty one
  - A folder is a project folder iff `PROJECT_FILE` is a file; a reader or writer takes it only with a real `RECORDS`
    folder, so the project's `LOCK` and `SLOT` lie in the folder itself; the 0.1.0 layout (a `project.yaml` directly in
    the folder and no `records/`) is refused with one message, never read or converted

This module does NOT:
  - Create, read, lock or move any file or folder
"""

import os
from pathlib import Path, PurePosixPath

OUTPUTS = PurePosixPath("outputs")  # in the shared folder: outputs and `.bib` cuts, beside `PDFS`, so their links `../pdfs/<name>` reach the PDFs
PDFS = PurePosixPath("pdfs")  # in the shared folder: the filed PDFs, named by work key, in the folders of their topic clusters (`project.pdfs`)
INBOX = PurePosixPath("inbox")  # the PDFs the user adds
ZOTERO = INBOX / "zotero"  # the PDFs `collect` takes from the user's Zotero library
RECORDS = PurePosixPath("records")  # everything the tool and the agent keep
PROJECT_FILE = RECORDS / "project.yaml"  # the file that makes a folder a project folder
TAXONOMY = RECORDS / "taxonomy"
WORKS = RECORDS / "works"
RESOURCES = RECORDS / "resources"
CANDIDATES = RECORDS / "candidates"  # the candidate ledger, a file per search run
EXCLUSIONS_FILE = RECORDS / "exclusions.yaml"  # the candidates, works and resources left out, with the reasons
READING = RECORDS / "reading"  # the page texts and the reading order for reading agents, replaced by every `texts` call
CONNECTIONS = RECORDS / "connections.txt"  # the connections without a label for the deck's diagrams, listed for an agent; beside it its answers
TRANSLATIONS = RECORDS / "translations"  # the project's own texts in its second language, a file per language, and the open ones for agents
FETCHED = RECORDS / "fetched"  # the fetched PDFs and their receipts
LEFT_OUT = RECORDS / "left_out"  # the filed PDFs of excluded works, kept out of the folder that is passed on
REPORTS = RECORDS / "reports"
BUILD_STATE = RECORDS / "build_state.json"  # what the next build compares: the checksums of the written outputs and of the works' records
ARCHITECTURE_FILE = RECORDS / "architecture.json"  # optional
ARCHITECTURE = RECORDS / "architecture"  # optional: the lane diagram and the figures
LOCK = RECORDS / "project.lock"  # every writer holds it through `common.locks.hold_project`; OneDrive allows no file named `.lock`
SLOT = RECORDS / ".write.tmp"  # the temporary file of every live write into the project
# the folders below `RECORDS` the writers write into: real folders, never a link
WRITE_FOLDERS = (WORKS, RESOURCES, TAXONOMY, REPORTS, FETCHED, CANDIDATES, READING, TRANSLATIONS)


def shared(folder: Path) -> Path:
    """Return the folder of a project that is passed on: the one in the project folder that has the project folder's own name."""
    return folder / os.path.basename(os.path.realpath(folder))  # noqa: PTH119 - of the real path, also for "." and a linked project


def outputs(folder: Path) -> Path:
    """Return the folder of the project's built outputs."""
    return shared(folder) / OUTPUTS


def pdfs(folder: Path) -> Path:
    """Return the folder of the project's filed PDFs."""
    return shared(folder) / PDFS


def require_records(folder: Path) -> None:
    """Refuse a folder that is no project folder of this version, so no lock file is created and no slot cleared in it.

    The checks run in this order: the layout of version 0.1.0 (a `project.yaml` directly in the folder, no `RECORDS`
    entry), a `RECORDS` that is a symbolic link, a `PROJECT_FILE` that is no file, and a missing shared folder (`shared`).
    A symbolic link at `PROJECT_FILE` counts as the file it leads to, as for `common_locks.enclosing_project`.

    Raises
    ------
    ValueError
        If the folder has the layout of version 0.1.0, with the one self-contained message that names the layout and says
        what to do (what moves into `RECORDS`, which old lock files are deleted); if `RECORDS` is a symbolic link, which
        would put the project's `LOCK` and `SLOT` into its target; or if the shared folder is missing, as in the layout of
        version 0.3.0 and after a rename of the project folder alone.
    FileNotFoundError
        If `PROJECT_FILE` is no file (missing, `RECORDS` missing or without it), so the folder is no project folder.

    """
    if (folder / PROJECT_FILE.name).is_file() and not os.path.lexists(folder / RECORDS):
        msg = (
            f"{folder} has the layout of version 0.1.0 ({PROJECT_FILE.name} directly in the folder); "
            f"this version needs {RECORDS}/: with no command running on it, delete the old lock files .review.lock and .project-write.file.tmp, "
            f"then move every entry except {OUTPUTS}/, {PDFS}/ and {INBOX}/ into {RECORDS}/"
        )
        raise ValueError(msg)
    if (folder / RECORDS).is_symlink():
        msg = f"{folder}: {RECORDS}/ is a symbolic link; a writer writes only into real folders"
        raise ValueError(msg)
    if not (folder / PROJECT_FILE).is_file():
        msg = f"{folder} is not a project folder: {PROJECT_FILE} is missing (init creates a project)"
        raise FileNotFoundError(msg)
    if not (home := shared(folder)).is_dir():
        msg = (
            f"{folder} has no folder {home.name}/, which holds {OUTPUTS}/ and {PDFS}/ and has the project folder's own name: rename the folder "
            f"that holds them when the project folder was renamed; a project of version 0.3.0 has them directly in {folder.name}/: "
            f"move both into a new folder {home.name}/ there and delete the line name: from {PROJECT_FILE}"
        )
        raise ValueError(msg)
