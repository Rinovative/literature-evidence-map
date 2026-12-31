"""
Shared file infrastructure of the tool.

Provides:
- files: atomic publication of a text or bytes file, under a new path (`write_new_text`, `write_new_bytes`, never overwrite) or in
  place of a file (`replace_text`, `replace_bytes`), and the deferral of SIGTERM and SIGINT around a block (`deferred_signals`)
- locks: locks of permanent lock files on a supported file system (`hold`, `hold_project`, `require_supported`; a refusal
  raises `LockError`, a RuntimeError), the clearing of the project's write slot (`clear_slot`), the project folder a path
  lies in (`enclosing_project`) and the refusal of a folder inside any project (`require_outside`)
- paths: the names of the entries of a project folder, relative to it (`OUTPUTS`, `PDFS`, `INBOX`, `RECORDS` with
  `PROJECT_FILE`, `TAXONOMY`, `WORKS`, `RESOURCES`, `CANDIDATES`, `EXCLUSIONS_FILE`, `READING`, `TRANSLATIONS`,
  `FETCHED`, `REPORTS`, `BUILD_STATE`, `ARCHITECTURE_FILE`, `ARCHITECTURE`, `LOCK` and `SLOT`) and the refusal of a folder that is no
  project folder of this version (`require_records`: the layout of version 0.1.0, a linked `RECORDS`, no `PROJECT_FILE`)
- system: what differs between Linux, macOS and Windows (`lock`, `file_system`, `retry` on a file another program may have open)
"""

from . import common_files as files
from . import common_locks as locks
from . import common_paths as paths
from . import common_system as system

__all__ = ["files", "locks", "paths", "system"]
