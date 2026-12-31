"""The works of a project a PDF is wanted for, as a list for a reference manager and as a page of links to click through.

Responsibilities:
  - Write `outputs/<name>-without-pdf.bib`, the entries of those works (`outputs_bib.render`), which Zotero imports
  - Write `outputs/<name>-without-pdf.html` beside it: the works by publisher, so that one login serves a group, the
    largest group first and those without a publisher last, in each the works that stay in the project without their PDF
    before those left out until it is there, which say so, and the core works first, each with a link to its page
    and a box to tick; a work with a free copy links to that copy and is marked free to read; a button opens the next
    `_AT_ONCE` pages of a group that are not ticked yet and ticks them
  - Publish both under the project lock like the outputs of a build (`outputs_build.publish`)

Design principles:
  - The page opens what the user clicks and nothing else: it downloads no PDF and needs no login, and the pages open in
    the user's own browser, where their access to a publisher counts
  - Self-contained and offline until a link is opened; the ticks stay in the browser
  - A work without a DOI leads to the page its search hit names (`records/candidates/`), without one to a
    search for its title

This module does NOT:
  - Look for a PDF (`sources_fetch`) or talk to Zotero (`sources_zotero_find`)

"""

import datetime as dt
import html
import json
import os
import urllib.parse
from collections.abc import Collection, Iterable, Mapping
from pathlib import Path
from types import MappingProxyType

from literature_evidence_map import common
from literature_evidence_map.project import project_candidates as candidates
from literature_evidence_map.project import project_schema as schema
from literature_evidence_map.project import project_store as store

from . import outputs_bib as bib
from . import outputs_build as build

_SEARCH = "https://scholar.google.com/scholar?q="
_AT_ONCE = 5  # pages a click opens: enough to keep going, few enough for a browser and a publisher
_TEXTS = MappingProxyType(
    {
        "de": {
            "heading": "PDFs zu holen",
            "intro": "Arbeiten mit «frei zugänglich» öffnen ohne Anmeldung; für die anderen einmal pro Verlag anmelden. Die Seiten öffnen und "
            "jedes PDF in den Ordner «inbox» des Projekts speichern. Wer das Projekt in Zotero sammelt, wählt dort dessen Sammlung und klickt "
            "stattdessen auf das Zotero-Symbol im Browser. Danach nimmt der Agent die PDFs auf. Öffnet sich nur eine Seite, müssen Pop-ups für "
            "diese Datei erlaubt sein.",
            "next": "Nächste {} öffnen",
            "search": "ohne DOI: Suche nach dem Titel",
            "aside": "aussortiert, bis das PDF da ist",
            "free": "frei zugänglich",
            "done": "alle Arbeiten haben ein PDF",
            "other": "Ohne Verlagsangabe",
        },
        "en": {
            "heading": "PDFs to obtain",
            "intro": "Works marked «free to read» open without signing in; for the others sign in once per publisher. Open the pages and save "
            "each PDF into the project's folder «inbox». If the project is collected in Zotero, select its collection there and click the "
            "Zotero button of the browser instead. Then the agent takes the PDFs in. If only one page opens, allow pop-ups for this file.",
            "next": "Open the next {}",
            "search": "no DOI: search for the title",
            "aside": "left out until its PDF is there",
            "free": "free to read",
            "done": "every work has a PDF",
            "other": "Publisher not known",
        },
    }
)
_PAGE = """<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>{title}</title><style>
:root{{color-scheme:light dark;--line:#8886}}
body{{font:16px/1.45 "Segoe UI",Arial,sans-serif;max-width:900px;margin:auto;padding:20px 16px 60px}}
h1{{font-size:24px;margin:0}}h2{{font-size:18px;margin:0}}
section{{margin-top:26px}}header{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center;justify-content:space-between}}
button{{font:inherit;padding:6px 12px;cursor:pointer}}
ul{{list-style:none;padding:0;margin:8px 0}}li{{display:flex;gap:10px;padding:7px 0;border-top:1px solid var(--line)}}
li.ticked{{opacity:.5}}small{{display:block;opacity:.75}}
</style></head><body><h1>{title}</h1><p>{intro}</p>
{groups}
<script>
const id={project}+'/',store={{
 get(k){{try{{return localStorage.getItem(k)}}catch{{return null}}}},
 set(k,v){{try{{localStorage.setItem(k,v)}}catch{{}}}}
}};
function tick(box,on){{box.checked=on;box.closest('li').classList.toggle('ticked',on);store.set(id+box.value,on?'1':'')}}
for(const box of document.querySelectorAll('input'))tick(box,store.get(id+box.value)==='1');
document.addEventListener('change',e=>tick(e.target,e.target.checked));
document.addEventListener('click',e=>{{
 const button=e.target.closest('button');if(!button)return;
 for(const box of [...button.closest('section').querySelectorAll('input:not(:checked)')].slice(0,{at_once})){{
  const page=window.open(box.closest('li').querySelector('a').href,'_blank');
  if(!page)break; // the browser blocks pop-ups: the work stays to do
  page.opener=null;tick(box,true);
 }}
}});
</script></body></html>
"""


def _group(work: schema.Work, other: str) -> str:
    """Return the publisher of the stored publication data, else the prefix of the DOI, which one publisher holds."""
    publication, doi = work.metadata.publication, work.metadata.doi
    if publication is not None and publication.publisher:
        return publication.publisher
    return f"DOI {schema.normalize_doi(doi).partition('/')[0]}" if doi else other


def render_page(  # noqa: PLR0913 - the project's names and language, its works, their pages and those left out
    title: str, name: str, works: Iterable[schema.Work], language: schema.Language, pages: Mapping[str, str], aside: Collection[str] = ()
) -> str:
    """Return the page of links for the works without a PDF (module Responsibilities); `pages` as `candidates.hit_pages` gives them.

    `aside` are the keys of the works left out until their PDF is there.
    """
    texts = _TEXTS[language]
    groups: dict[str, list[schema.Work]] = {}
    for work in works:
        groups.setdefault(_group(work, texts["other"]), []).append(work)
    sections = []
    for publisher, group in sorted(groups.items(), key=lambda item: (item[0] == texts["other"], -len(item[1]), item[0])):
        rows = []
        for work in sorted(group, key=lambda work: (work.key in aside, not work.classification.core, work.metadata.citation_label, work.key)):
            access = work.metadata.open_access
            free = access.url if access is not None and access.is_oa else None  # the free copy, which the DOI need not lead to
            page = free or candidates.address(work, pages)
            link = page or f"{_SEARCH}{urllib.parse.quote_plus(work.metadata.title)}"
            note = ("" if page else f" · {texts['search']}") + (f" · {texts['aside']}" if work.key in aside else "")
            note += f" · {texts['free']}" if free else ""
            rows.append(
                f'<li><input type="checkbox" value="{html.escape(work.key)}" aria-label="{html.escape(work.metadata.title)}"><div>'
                f'<a href="{html.escape(link)}" target="_blank" rel="noopener">{html.escape(work.metadata.title)}</a>'
                f"<small>{html.escape(work.metadata.citation_label + note)}</small></div></li>"
            )
        button = f"<button>{html.escape(texts['next'].format(_AT_ONCE))}</button>"
        head = f"<header><h2>{html.escape(publisher)} ({len(group)})</h2>{button}</header>"
        sections.append(f"<section>{head}<ul>{''.join(rows)}</ul></section>")
    heading = html.escape(f"{texts['heading']} · {title}")
    body = "\n".join(sections) or f"<p>{html.escape(texts['done'])}</p>"
    project = json.dumps(name).replace("<", "\\u003c")
    return _PAGE.format(lang=language, title=heading, intro=html.escape(texts["intro"]), groups=body, project=project, at_once=_AT_ONCE)


def write_missing(path: Path, *, now: dt.datetime) -> tuple[int, tuple[Path, ...], tuple[Path, ...]]:
    """Write the list and the page of the works a PDF is wanted for (`Project.wanted`), in place of the previous ones.

    Parameters
    ----------
    path : Path
        Project folder on a supported file system; its real path is locked and written into.
    now : datetime.datetime
        The time that names a kept file.

    Returns
    -------
    tuple[int, tuple[Path, ...], tuple[Path, ...]]
        The number of works, the written files, and where earlier ones changed by hand are kept.

    Raises
    ------
    ValueError
        If the project does not load or a path of the files holds no regular file.
    common.locks.LockError
        If another writer holds the project lock, or the project lies on no supported file system.

    """
    folder = Path(os.path.realpath(path))
    common.locks.require_supported(folder)
    with common.locks.hold_project(folder, build.HELD):
        project = store.load_project(folder)
        settings, works = project.settings, project.wanted
        stem = f"{folder.name}-without-pdf"
        contents = {
            build.own_target(folder, common.paths.outputs(folder), f"{stem}.bib"): bib.render(works, settings.language)[0],
            build.own_target(folder, common.paths.outputs(folder), f"{stem}.html"): render_page(
                settings.title,
                folder.name,
                works.values(),
                settings.language,
                candidates.hit_pages(folder, project),
                {item.id for item in project.exclusions},
            ).encode("utf-8"),
        }
        kept = [build.publish(folder, build.read_state(folder), target, data, now) for target, data in contents.items()]
    return len(works), tuple(contents), tuple(old for old in kept if old is not None)
