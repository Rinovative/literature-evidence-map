"""Tests of the one sorting of a project's works: sections of clusters and sub-themes, and the folder of a work's PDF.

Responsibilities:
  - Check the sections of two clusters, one with two sub-themes listed around it: numbers, numbered names, deck titles,
    cell texts and folders, each cluster directly followed by its sub-themes in file order
  - Check the folder of a work's PDF per branch: cluster, sub-theme, a subfolder for a tier that is not core, a core
    tier directly in the section, a project without tiers and a work without cluster
  - Check the one order of the works: a chapter per tier in the order of the settings, the works without a tier last;
    inside a chapter the sections in order without empty ones, then the works without cluster; inside a section the
    newest first (without year last), then citation label, then key; one chapter for a project without tiers

Design principles:
  - Records are built in memory as a `project_store.Project`; the sorting reads no file

This module does NOT:
  - Move PDFs (test_project_pdfs) or check the parent rule of the store (test_project_store)
"""

from pathlib import PurePosixPath

import pytest

from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_sorting as sorting
from literature_evidence_map.project import project_store as store

CLUSTERS = (  # a sub-theme listed before its cluster still follows it
    schema.TopicCluster(key="flow-a", label="Wirbel", short="Wirbel", parent="flow"),
    schema.TopicCluster(key="noise", label="Rauschen und Streuung", short="Rauschen"),
    schema.TopicCluster(key="flow", label="Strömung", short="Strömung"),
    schema.TopicCluster(key="flow-b", label="Grenzschicht", short="Grenzschicht", parent="flow"),
)
TIERS = [
    schema.Tier(key="K", label="Kernliteratur", description="d", core=True),
    schema.Tier(key="V", label="Vergleichsliteratur", description="d", core=False),
]


def _project(*, tiers: bool = True) -> store.Project:
    weights = schema.EdgeTypeWeights(cites=1, compares=1, uses=1, extends=1, hierarchy=1, block=1, describes=1, refers=1)
    settings = schema.ProjectSettings(
        schema_version=3, title="T", language="de", search_allowed=False, edge_type_weights=weights, tiers=TIERS if tiers else []
    )
    return store.Project(settings, store.Taxonomy((), CLUSTERS, (), (), (), (), ()), {}, {})


def _work(cluster: str | None, tier: str | None) -> schema.Work:
    classification = {"core": False, "cluster": cluster, "tier": tier}
    data = {"key": "2020_Work", "legacy_id": "W", "metadata": {"title": "W", "citation_label": "W (2020)"}, "display": {"title": "W"}}
    return schema.Work.model_validate(data | {"classification": classification})


def test_sections_number_each_cluster_and_then_its_sub_themes_with_titles_texts_and_folders() -> None:
    sections = sorting.sections(_project().taxonomy)
    assert [item.name for item in sections] == ["1 Rauschen und Streuung", "2 Strömung", "2.1 Wirbel", "2.2 Grenzschicht"]
    shown = [(item.key, item.root, item.numbers, item.title, item.text, item.folder.as_posix()) for item in sections]
    assert shown == [
        ("noise", "noise", (1,), "1 Rauschen und Streuung", "Rauschen und Streuung", "01_Rauschen"),
        ("flow", "flow", (2,), "2 Strömung", "Strömung", "02_Stroemung"),
        (
            "flow-a",
            "flow",
            (2, 1),
            "2.1 Strömung · Wirbel",
            "Strömung \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} Wirbel",
            "02_Stroemung/02.01_Wirbel",
        ),
        (
            "flow-b",
            "flow",
            (2, 2),
            "2.2 Strömung · Grenzschicht",
            "Strömung \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} Grenzschicht",
            "02_Stroemung/02.02_Grenzschicht",
        ),
    ]
    assert sorting.section_of(_project().taxonomy, _work("flow-b", None)) == sorting.sections(_project().taxonomy)[3]


@pytest.mark.parametrize(
    ("cluster", "tier", "tiers", "folder"),
    [
        ("noise", "K", True, "01_Rauschen"),  # a core tier lies directly in its section
        ("flow-a", "V", True, "02_Stroemung/02.01_Wirbel/V"),  # a tier that is not core: the subfolder of its key
        ("flow", None, True, "02_Stroemung"),  # no tier
        ("noise", "V", False, "01_Rauschen"),  # a project without tiers
        (None, "V", True, ""),  # no cluster: directly in pdfs/
    ],
)
def test_the_folder_of_a_pdf_follows_section_and_tier(cluster: str | None, tier: str | None, *, tiers: bool, folder: str) -> None:
    assert sorting.pdf_folder(_project(tiers=tiers), _work(cluster, tier)) == PurePosixPath(folder)


def test_the_chapters_follow_tiers_then_sections_and_inside_a_section_year_label_and_key() -> None:
    placed = {  # key: cluster, tier, year, citation label
        "2020_A": ("flow-a", "K", 2020, "A"),
        "2021_B": ("flow-a", "K", 2021, "Z"),  # newer first, whatever its label
        "2022_C": ("noise", None, 2022, "C"),  # no tier: its own chapter, after the tiers of the settings
        "2023_D": ("noise", "K", 2023, "C"),
        "2024_E": (None, "K", 2024, "E"),  # no cluster: last in its chapter
        "2019_F": ("noise", "K", 2023, "C"),  # same year and label: the key decides
        "2025_G": ("noise", "K", 2023, "B"),  # same year: the label, not the key
        "1999_H": ("noise", "K", None, "A"),  # without year: last in its section
        "2025_I": ("flow-a", "V", 2025, "I"),
    }
    works = {}
    for key, (cluster, tier, year, label) in placed.items():
        work = _work(cluster, tier)
        metadata = work.metadata.model_copy(update={"year": year, "citation_label": label})
        works[key] = work.model_copy(update={"key": key, "metadata": metadata})
    chapters = sorting.chapters(store.Project(_project().settings, _project().taxonomy, works, {}))
    shown = [
        (chapter.tier and chapter.tier.key, [(section and section.key, [work.key for work in group]) for section, group in chapter.groups])
        for chapter in chapters
    ]
    assert shown == [  # flow and flow-b empty
        ("K", [("noise", ["2025_G", "2019_F", "2023_D", "1999_H"]), ("flow-a", ["2021_B", "2020_A"]), (None, ["2024_E"])]),
        ("V", [("flow-a", ["2025_I"])]),
        (None, [("noise", ["2022_C"])]),
    ]
    [only] = sorting.chapters(store.Project(_project(tiers=False).settings, _project().taxonomy, works, {}))
    assert (only.tier, [work.key for work in only.works][:3]) == (None, ["2025_G", "2019_F", "2023_D"])
