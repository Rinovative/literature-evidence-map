"""Preview of the figures of works: what the deck build can cut, as image files in the cache folder for the agent to look at.

Responsibilities:
  - Resolve every figure caption of a work's filed PDF (`evidence_figures.list_captions`) and every figure stored in its
    `slide`, a stored region included, each alone and against the deck's display box (`outputs_slides.DISPLAY_BOX`), and
    write each crop as a PNG (`write_previews`)
  - Write each page of these figures once as an image with a grid of tenths, whose labels are the shares a figure's
    `region` is given in, also where a crop was made, since a poor crop needs a region too
  - Name a work without a filed PDF as `no_pdf`, as the deck does

Design principles:
  - The deck's own cutter and display box decide, so the deck shows a figure alone on its slide exactly as previewed
  - The project is only read, without its lock: the images go below `<cache>/figures/`, page texts the cache lacks into
    its `pages/` as for every command, and both must lie outside every project (`common.locks.require_outside`)
  - An unknown key, a missing cache folder or one inside a project refuses the call before anything is written
  - A work's preview replaces its previous one: only the PNG files of its own folder are removed. Each image is written
    as it is made, so a PDF refused midway leaves the previews made until then

This module does NOT:
  - Choose or store figures, find or cut a region (`evidence_figures`), arrange a pair or build the deck
    (`outputs_slides`), or load the project

Notes:
  Files in `<cache>/figures/<key>/`:
    `p<page>_<n>.png` the crop of the n-th caption of the page, `slide_<group>_<member>.png` the crop of a stored
    figure, `page_<page>.png` the image of a page, `_PAGE_WIDTH` pixels wide.

"""

import contextlib
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import pypdfium2 as pdfium  # type: ignore[import-untyped]  # pypdfium2 ships no py.typed marker
from PIL import Image, ImageDraw, ImageFont

from literature_evidence_map import common, evidence, sources
from literature_evidence_map.project import project_pdfs as pdfs
from literature_evidence_map.project import project_store as store

from . import outputs_slides as slides

FOLDER = "figures"  # the folder of the previews in the cache folder
_PAGE_WIDTH = 1000  # pixels
_GRID, _LABEL = (150, 190, 255), (0, 70, 200)  # the colours of the grid lines and of their labels
_LABEL_SIZE = 18  # pixels


@dataclass(frozen=True, slots=True)
class PreviewedFigure:
    """The outcome of one figure: `name` its file's stem, `reason` None when it was cut, `file` its crop, else its page's image.

    `no_pdf` names a work without a filed PDF, which has no page, name, caption or file; a page the PDF does not have
    has no file.
    """

    work: str
    page: int | None
    name: str
    reason: str | None
    file: Path | None
    caption: str


def _page_image(document: pdfium.PdfDocument, number: int) -> Image.Image:
    """Return a page as PDFium renders it for a crop, with light lines at every tenth and their shares at the top and left edge."""
    with contextlib.closing(document[number - 1]) as page:
        scale = _PAGE_WIDTH / page.get_width()
        with contextlib.closing(page.render(scale=scale, draw_annots=False, may_draw_forms=False, rev_byteorder=True)) as bitmap:
            image = bitmap.to_pil().convert("RGB")  # a copy: the bitmap's buffer is released here
    draw, font = ImageDraw.Draw(image), ImageFont.load_default(_LABEL_SIZE)
    for tenth in range(1, 10):
        x, y = image.width * tenth // 10, image.height * tenth // 10
        draw.line((x, 0, x, image.height), fill=_GRID)
        draw.line((0, y, image.width, y), fill=_GRID)
        for place, anchor in (((x, 4), "mt"), ((4, y), "lm")):
            draw.text(place, str(tenth / 10), font=font, anchor=anchor, fill=_LABEL, stroke_width=3, stroke_fill="white")
    return image


def _requests(project: store.Project, key: str, pages: Sequence[str]) -> list[tuple[str, evidence.figures.FigureRequest]]:
    """Return the figures to resolve with their names: every caption of the page texts, then every figure stored in the work's slide."""
    counts: Counter[int] = Counter()
    found = []
    for page, caption in evidence.figures.list_captions(pages):
        counts[page] += 1
        found.append((f"p{page:03d}_{counts[page]:02d}", evidence.figures.FigureRequest(page, caption)))
    slide = project.works[key].slide
    return found + [
        (f"slide_{group}_{member}", evidence.figures.FigureRequest(item.page, item.caption, item.region))
        for group, items in enumerate(slide.figures if slide is not None else [], start=1)
        for member, item in enumerate(items, start=1)
    ]


def _preview(project: store.Project, key: str, pdf: Path, cache: Path, folder: Path) -> list[PreviewedFigure]:
    """Write the page images and crops of a work with a filed PDF into its preview folder and return its outcomes."""
    texts = sources.identify.load_texts(pdf, cache)
    requests = _requests(project, key, texts.pages)
    folder.mkdir(parents=True, exist_ok=True)
    with pdfium.PdfDocument(pdf) as document:
        for page in sorted({request.page for _, request in requests if request.page <= len(document)}):
            _page_image(document, page).save(folder / f"page_{page:03d}.png")
    outcomes = []
    for name, request in requests:
        (crop,) = evidence.figures.resolve_figures(pdf, texts, [request], display=slides.DISPLAY_BOX)
        file = folder / (f"page_{request.page:03d}.png" if crop.image is None else f"{name}.png")
        if crop.image is not None:
            file.write_bytes(crop.image)
        outcomes.append(PreviewedFigure(key, request.page, name, crop.refusal, file if file.exists() else None, request.caption))
    return outcomes


def write_previews(project: store.Project, folder: Path, cache: Path, keys: Sequence[str]) -> tuple[PreviewedFigure, ...]:
    """Write the crops and page images of works into `<cache>/figures/<key>/`, in place of their previous ones, and return every outcome.

    Parameters
    ----------
    project : store.Project
        The loaded project.
    folder : Path
        Its folder, whose `pdfs/` holds the filed PDFs.
    cache : Path
        Existing cache folder outside every project, whose `pages/` serves the page texts (`sources_identify.load_texts`).
    keys : Sequence[str]
        The works to preview.

    Returns
    -------
    tuple[PreviewedFigure, ...]
        Per work in the order given the captions of its PDF in page order, then the figures its slide stores; one
        `no_pdf` outcome for a work without a filed PDF.

    Raises
    ------
    ValueError
        If a key names no work of the project, two files below `pdfs/` share a name (each before anything is written),
        or a PDF cannot be read or its page texts are refused.
    FileNotFoundError
        If the cache folder or its `pages/` does not exist, once a work with a filed PDF needs its page texts.
    common.locks.LockError
        If the cache or a work's folder in it lies inside a project folder; before anything is written.

    """
    if unknown := [key for key in keys if key not in project.works]:
        msg = f"no work of the project has the key {', '.join(unknown)}"
        raise ValueError(msg)
    targets = {key: cache / FOLDER / key for key in keys}
    common.locks.require_outside(cache, cache / FOLDER, *targets.values())
    filed = pdfs.pdf_files(folder)
    outcomes: list[PreviewedFigure] = []
    for key, target in targets.items():
        for old in target.glob("*.png"):  # none without the folder
            old.unlink()
        record = project.works[key].metadata.pdf
        pdf = None if record is None else filed.get(record.name)
        if pdf is None:
            outcomes.append(PreviewedFigure(key, None, "", "no_pdf", None, ""))
        else:
            outcomes += _preview(project, key, pdf, cache, target)
    return tuple(outcomes)
