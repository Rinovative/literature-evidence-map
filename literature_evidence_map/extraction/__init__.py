"""
Inputs the agent steps share (REFERENCE.md section 3).

Provides:
- inputs: PDF page texts and the page file an agent reads (`pdf_pages`, `render_pages`)
- reading: the reading folder `records/reading/` of the reading agents: page texts, work list and reading order as files
  (`write_texts`, `render_brief`, `example`)
"""

from . import extraction_inputs as inputs
from . import extraction_reading as reading

__all__ = ["inputs", "reading"]
