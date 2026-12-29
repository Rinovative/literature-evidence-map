"""Creation of a new, empty literature project folder: the one template every project fills.

Responsibilities:
  - Write `records/project.yaml` (`schema_version` 3, the title and language, all three
    outputs, search allowed, the edge type weights `EDGE_TYPE_WEIGHTS`, every other field left at its schema default),
    the seven taxonomy files of `project_store.Taxonomy` and `records/exclusions.yaml` as empty lists (the vocabularies
    `areas` and `methods` stay absent) and the empty folders the commands write into (`common.paths.WRITE_FOLDERS`,
    `inbox/` and the shared folder with `outputs/` and `pdfs/`)
  - Refuse a folder name that is no plain word chain, longer than `MAX_NAME` or that of a folder beside the shared one: the
    outputs and the shared folder carry it, and it stands twice in the path of every PDF
  - Check that the staged folder loads (`project_store.load_project`) and publish it whole

Design principles:
  - All or nothing: the project is staged in a private folder beside the target, then published by claiming the
    target with `mkdir` and one rename onto that claimed empty folder, so an entry that appears there meanwhile, an
    empty folder included, refuses; on any failure the staging folder is removed and the claim released, and one that a
    killed run left there goes with the next creation of the same name, when it holds nothing but that project. A
    project's name never starts with a dot, so no project is ever taken for such a leftover
  - The staged project has its final name already, inside the private folder, since its shared folder has that name
  - The new folder's parent must exist, lie outside every project (`common.locks.require_outside`) and on a local file
    system (`common.locks.require_local`, the check every writer of the project makes), else nothing is created

This module does NOT:
  - Fill the taxonomy, tiers or matrices, import PDFs or search (the agent and the other commands do)

"""

import contextlib
import dataclasses
import glob
import re
import shutil
import tempfile
from pathlib import Path
from types import MappingProxyType

from literature_evidence_map import common

from . import project_schema as schema
from . import project_store as store

# The default edge-type weights of a new project (REFERENCE.md section 4); every edge type the schema knows.
EDGE_TYPE_WEIGHTS = MappingProxyType(
    {"cites": 1.0, "compares": 2.0, "uses": 2.0, "extends": 3.0, "hierarchy": 3.0, "block": 2.0, "describes": 2.0, "refers": 1.0}
)
MAX_NAME = 34  # characters of a project's name: with it every PDF name keeps its 80 characters (`project_keys.pdf_name_limit`)
_NAME = re.compile(rf"[A-Za-z0-9][A-Za-z0-9_-]{{0,{MAX_NAME - 1}}}")
_TAKEN = {common.paths.INBOX.name, common.paths.RECORDS.name}  # beside the shared folder, which has the project's name


def _stage(staging: Path, title: str, language: schema.Language) -> None:
    """Write the empty project into the staging folder, which has the project's name."""
    settings = schema.ProjectSettings.model_validate(
        {
            "schema_version": schema.SCHEMA_VERSION,
            "title": title,
            "language": language,
            "outputs": ["html", "xlsx", "pptx"],
            "search_allowed": True,
            "edge_type_weights": dict(EDGE_TYPE_WEIGHTS),
        }
    )
    inside = [staging / name for name in (*common.paths.WRITE_FOLDERS, common.paths.INBOX)]
    for folder in (*inside, common.paths.outputs(staging), common.paths.pdfs(staging)):
        folder.mkdir(parents=True)  # the staging folder and `records/` are made with their first folder
    store.write_record(staging / common.paths.PROJECT_FILE, settings)
    for field in dataclasses.fields(store.Taxonomy):
        if field.name not in store.VOCABULARIES:
            store.write_record(staging / common.paths.TAXONOMY / f"{field.name}.yaml", [])
    store.write_record(staging / common.paths.EXCLUSIONS_FILE, [])
    store.load_project(staging)  # the template loads, or nothing is published


def init_project(folder: Path, title: str, language: schema.Language) -> None:
    """Create the new project folder with the empty template (module responsibilities).

    Raises
    ------
    FileExistsError
        If an entry exists at the folder (a symbolic link included), before anything is written, or appears before the
        publication.
    FileNotFoundError
        If the folder's parent does not exist.
    common.locks.LockError
        If the parent lies inside a project folder or on no local file system (`common.locks.require_local`); before
        anything is written.
    ValueError
        If the folder name is not made of 1 to `MAX_NAME` ASCII letters, digits, `_` and `-`, a letter or digit first, or is that
        of a folder every project has, before anything is written, or the title gives no valid `project.yaml`.

    """
    if folder.exists(follow_symlinks=False):
        msg = f"{folder} exists; a project is created only as a new folder"
        raise FileExistsError(msg)
    if _NAME.fullmatch(folder.name) is None or folder.name.casefold() in _TAKEN:
        msg = (
            f"{folder.name}: a project's name is 1 to {MAX_NAME} ASCII letters, digits, _ and -, starting with a letter or digit, "
            f"and not {' or '.join(sorted(_TAKEN))}, a folder of every project"
        )
        raise ValueError(msg)
    parent = folder.parent.resolve()
    if not parent.is_dir():
        msg = f"{folder.parent} is no existing folder; create it first"
        raise FileNotFoundError(msg)
    common.locks.require_outside(parent)
    common.locks.require_local(parent)  # every writer of the project refuses a folder there, so the project is not created
    target = parent / folder.name
    prefix = f".{folder.name}.init-"
    for left in parent.glob(f"{glob.escape(prefix)}*"):  # of a killed run: nothing but the empty template
        if left.is_dir() and all(entry.name == folder.name for entry in left.iterdir()):
            shutil.rmtree(left, ignore_errors=True)
    staging = Path(tempfile.mkdtemp(prefix=prefix, dir=parent))
    try:
        draft = staging / folder.name
        _stage(draft, title, language)
        common.files.sync_tree(draft)
        try:
            target.mkdir()  # claims the name; any entry that appeared meanwhile refuses
        except FileExistsError as error:
            msg = f"{folder} appeared while the project was staged; nothing was published"
            raise FileExistsError(msg) from error
        try:
            draft.rename(target)  # replaces only the empty folder claimed above
        except BaseException:
            with contextlib.suppress(OSError):
                target.rmdir()
            raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    common.files.sync_path(parent)
