"""Quote rule of an item of a work or resource: whether it needs a primary quote and which locators hold it.

Responsibilities:
  - Decide whether an item is quote-required and name its primary locators (`quote_required`, `primary_locators`), the
    one rule by which the outputs give an item its status (`outputs_checks.item_status`)
  - Name the further passages of an item (`supporting_locators`) by the same path resolution; they never decide its
    status
  - Name the item a short answer rests on for a source it names (`answer_item`)

Design principles:
  - One closed list of item kinds (module notes); an item that holds no value, a `?` or en-dash cell and every other field
    are not quote-required and have none
  - A malformed path or one that does not resolve is refused by `project_schema.resolve_field`

This module does NOT:
  - Verify quotes against the PDF, set a locator status or write a record

Notes:
  Primary locators by item path:
    `claims.<name>`, `matrix.scope`: the statement's `locator`; `product.setup` too, quote-required only when that
    locator cites a PDF (a catalogue setup is not PDF-checkable)
    `matrix.cells.<column>` with a positive code: `matrix.locators.<column>`, none while it is absent
    `implementations[<id>]`: `how.locator` and, when a transfer exists, the transfer's locator (the paper premise)
    `relations[<id>]`: `citing`; `described_by`, `work_links[<id>]`: `locator`
  Further passages by item path: the `supporting` of a statement or of `relations[<id>]`; for `implementations[<id>]` the
  `supporting` of `how`, then of `transfer`; every other item has none.

"""

import re

from . import project_schema as schema

_CELL_PREFIX = "matrix.cells."
NO_EVIDENCE_CODES = frozenset({"?", chr(0x2013)})  # "no reliable evidence" and "not applicable" (en dash): no quote needed

_IMPLEMENTATION = re.compile(r"implementations\[[^\]]+\]")  # an implementation as a whole, not one of its statements


def answer_item(path: str) -> str:
    """Return the item a short answer rests on: of an implementation as a whole what it does (`how`), not what could be transferred."""
    return f"{path}.how" if _IMPLEMENTATION.fullmatch(path) else path


def _destinations(owner: schema.Work | schema.Resource, path: str) -> tuple[bool, list[schema.Locator], list[schema.Locator]]:
    """Return whether the item at the path is quote-required, its primary locators and its further passages (module notes)."""
    if path.startswith(_CELL_PREFIX) and isinstance(owner, schema.Work) and path.count(".") == _CELL_PREFIX.count("."):
        column = path.removeprefix(_CELL_PREFIX)
        code = owner.matrix.cells.get(column)
        if not code or set(code.split("+")) <= NO_EVIDENCE_CODES:
            return False, [], []
        return True, [owner.matrix.locators[column]] if column in owner.matrix.locators else [], []
    value = schema.resolve_field(owner, path)
    if isinstance(value, schema.Implementation):
        statements = [value.how, *([value.transfer] if value.transfer else [])]
        return True, [item.locator for item in statements], [locator for item in statements for locator in item.supporting]
    if isinstance(value, schema.Relation):
        return True, [value.citing], list(value.supporting)
    if isinstance(value, schema.DescribedBy | schema.ResourceWorkLink):
        return True, [value.locator], []
    if isinstance(value, schema.Statement):
        cites_pdf = path != "product.setup" or value.locator.source.artifact == "pdf"  # a catalogue setup is no PDF item
        return cites_pdf, [value.locator], list(value.supporting)
    return False, [], []


def quote_required(owner: schema.Work | schema.Resource, path: str) -> bool:
    """Return whether the item at the path needs a primary quote the code confirmed in the PDF text.

    Raises
    ------
    LookupError
        If the path is no field path or names nothing on the record (a matrix cell always resolves).

    """
    return _destinations(owner, path)[0]


def primary_locators(owner: schema.Work | schema.Resource, path: str) -> list[schema.Locator]:
    """Return the primary locators of the item at the path, the destinations of its primary quotes (module notes).

    Raises
    ------
    LookupError
        If the path is no field path or names nothing on the record (a matrix cell always resolves).

    """
    return _destinations(owner, path)[1]


def supporting_locators(owner: schema.Work | schema.Resource, path: str) -> list[schema.Locator]:
    """Return the further passages of the item at the path (module notes), which never decide its status.

    Raises
    ------
    LookupError
        If the path is no field path or names nothing on the record (a matrix cell always resolves).

    """
    return _destinations(owner, path)[2]
