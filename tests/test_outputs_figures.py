"""Tests of the figure preview and its command `figures` on the deck tests' project with a PDF built in the test.

Responsibilities:
  - Check the command on a work with one caption that is cut, one that is refused, a stored region and a stored figure on
    a page the PDF does not have, and on a work without PDF: the printed lines, the files (the crops as the deck cuts
    them, each page with a figure once with its grid and labels), the images of an earlier preview removed and other
    files kept, and the project folder unchanged
  - Check the refusals before anything is written: an unknown key, a cache inside a project, a missing cache folder

Design principles:
  - The project comes from test_outputs_slides, the PDF pages from test_evidence_figures

This module does NOT:
  - Test the figure crops, the listed captions or the page-text cache themselves (their own tests)
"""

from pathlib import Path

import pytest
from PIL import Image
from test_evidence_figures import RASTER_CAPTION, RASTER_PAGE, TWO_SIDES, TWO_SIDES_CAPTION, _pdf, _region
from test_outputs_slides import FIRST, SECOND, project  # noqa: F401 - the fixture serves this module too

from literature_evidence_map import cli
from literature_evidence_map.common import common_paths as paths
from literature_evidence_map.outputs import outputs_figures as figures
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store


def _content(folder: Path) -> dict[Path, bytes | None]:
    return {path: path.read_bytes() if path.is_file() else None for path in folder.rglob("*")}


def test_figures_writes_the_crops_and_the_page_of_every_figure_and_leaves_the_project_unchanged(
    project: Path,  # noqa: F811 - the imported fixture
    capsys: pytest.CaptureFixture[str],
) -> None:
    (paths.pdfs(project) / f"{FIRST}.pdf").write_bytes(_pdf([RASTER_PAGE, TWO_SIDES]))
    work = store.load_project(project).works[FIRST]
    assert work.slide is not None
    stored = schema.SlideFigure(page=2, caption=TWO_SIDES_CAPTION, region=_region(150, 500, 450, 660))
    absent = schema.SlideFigure(page=3, caption="Figure 9: On a page the PDF does not have")
    slide = work.slide.model_copy(update={"figures": [[stored], [absent]]})
    store.write_record(project / "records" / "works" / f"{FIRST}.yaml", work.model_copy(update={"slide": slide}))
    cache = project.parent / "cache"
    folder = cache / "figures" / FIRST
    folder.mkdir(parents=True)
    for name in ("p009_01.png", "notes.txt"):
        (folder / name).write_text("earlier", encoding="utf-8")
    before = _content(project)

    assert cli.main(["figures", "--project", str(project), "--cache", str(cache), FIRST, SECOND]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"{FIRST}\tpage 1\tp001_01\tcut\tp001_01.png\t{RASTER_CAPTION}",
        f"{FIRST}\tpage 2\tp002_01\tcompeting_regions\tpage_002.png\t{TWO_SIDES_CAPTION}.",
        f"{FIRST}\tpage 2\tslide_1_1\tcut\tslide_1_1.png\t{TWO_SIDES_CAPTION}",
        f"{FIRST}\tpage 3\tslide_2_1\tcaption_not_on_page\t-\tFigure 9: On a page the PDF does not have",
        f"{SECOND}\tpage -\t-\tno_pdf\t-\t",
        f"folder: {cache / 'figures'}/<key>/",
    ]
    assert _content(project) == before
    assert {path.name for path in folder.iterdir()} == {"p001_01.png", "page_001.png", "page_002.png", "slide_1_1.png", "notes.txt"}
    with Image.open(folder / "slide_1_1.png") as crop:
        assert crop.size == pytest.approx((204 * 300 / 72, 124 * 300 / 72), abs=8)  # the upper figure alone
    with Image.open(folder / "page_002.png") as page:
        assert page.width == pytest.approx(1000, abs=1)
        assert page.getpixel((page.width * 9 // 10, page.height // 2 + 60)) == figures._GRID  # a line on white
        assert figures._LABEL in {page.getpixel((x, y)) for x in range(4, 30) for y in range(page.height // 10 - 9, page.height // 10 + 9)}


def test_figures_refuses_an_unknown_key_and_a_cache_in_a_project_or_without_folder_before_it_writes(
    project: Path,  # noqa: F811 - the imported fixture
    capsys: pytest.CaptureFixture[str],
) -> None:
    before = _content(project.parent)
    cache = project.parent / "cache"
    for place, key, message in (
        (cache, "2020_Nobody_Knows", "no work of the project has the key 2020_Nobody_Knows"),
        (paths.outputs(project), FIRST, "lies inside the project folder"),
        (project.parent / "missing", FIRST, str(Path("missing/pages"))),
    ):
        with pytest.raises(SystemExit) as exit_info:
            cli.main(["figures", "--project", str(project), "--cache", str(place), FIRST, key])
        assert exit_info.value.code == 1
        assert message in capsys.readouterr().err
    assert _content(project.parent) == before
