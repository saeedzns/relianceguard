"""Fetch bibliographic metadata for DOIs/arXiv IDs from Crossref, OpenAlex and arXiv.

Used to verify citations in research/source_register.csv: titles, authors, year and venue are
taken from these registries, never typed from memory. Output: JSON lines on stdout.
Usage: python scripts/fetch_source_metadata.py 10.1145/xxx arXiv:2501.10909 ...
"""

from __future__ import annotations

import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "relianceguard-citation-check/0.1"}


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def _abstract_from_inverted(inv: dict | None) -> str | None:
    if not inv:
        return None
    pos = [(i, w) for w, idx in inv.items() for i in idx]
    return " ".join(w for _, w in sorted(pos))


def arxiv(aid: str) -> dict:
    x = _get(f"https://export.arxiv.org/api/query?id_list={aid}")
    ns = {"a": "http://www.w3.org/2005/Atom", "ar": "http://arxiv.org/schemas/atom"}
    e = ET.fromstring(x).find("a:entry", ns)
    jr = e.find("ar:journal_ref", ns)
    doi = e.find("ar:doi", ns)
    return {
        "id": f"arXiv:{aid}",
        "title": re.sub(r"\s+", " ", e.findtext("a:title", "", ns)).strip(),
        "authors": [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)],
        "year": e.findtext("a:published", "", ns)[:4],
        "venue": "arXiv preprint" + (f" (journal_ref: {jr.text})" if jr is not None else ""),
        "doi": doi.text if doi is not None else None,
        "abstract": re.sub(r"\s+", " ", e.findtext("a:summary", "", ns)).strip(),
        "source": "arXiv API",
    }


def doi(d: str) -> dict:
    out: dict = {"id": d}
    try:
        m = json.loads(_get("https://api.crossref.org/works/" + urllib.parse.quote(d)))["message"]
        out.update(
            title=(m.get("title") or [""])[0],
            authors=[f"{a.get('given', '')} {a.get('family', '')}".strip() for a in m.get("author", [])],
            year=(m.get("issued", {}).get("date-parts") or [[None]])[0][0],
            venue=(m.get("container-title") or [m.get("publisher")])[0],
            type=m.get("type"),
            source="Crossref",
        )
    except Exception as exc:  # noqa: BLE001
        out["crossref_error"] = str(exc)
    try:
        o = json.loads(_get("https://api.openalex.org/works/doi:" + urllib.parse.quote(d)))
        out["abstract"] = _abstract_from_inverted(o.get("abstract_inverted_index"))
        out["open_access_url"] = (o.get("open_access") or {}).get("oa_url")
        out.setdefault("title", o.get("title"))
    except Exception as exc:  # noqa: BLE001
        out["openalex_error"] = str(exc)
    return out


if __name__ == "__main__":
    for ident in sys.argv[1:]:
        try:
            rec = arxiv(ident.split(":", 1)[1]) if ident.lower().startswith("arxiv:") else doi(ident)
        except Exception as exc:  # noqa: BLE001
            rec = {"id": ident, "error": str(exc)}
        print(json.dumps(rec, ensure_ascii=False), flush=True)
