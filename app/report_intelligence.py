"""
MEDORA AI — Report Intelligence
================================
Shared engine used by the Patient, Student and Doctor dashboards to turn a
diagnosis/report into:

  1. A deep clinical analysis (treatment history, medication success rate,
     how the disease differs from normal, patient impact, side effects,
     resistance/prior-treatment-failure, comorbidities/other medications).
  2. Study material: real research paper links (PubMed), real book/e-book
     links (Google Books), real YouTube videos (only if YOUTUBE_API_KEY is
     configured), and an AI-curated study summary.

Analysis is routed to Claude first (task="report_analysis"); study-material
curation is routed to Gemini first (task="study_material") - see
app/ai_router.py TASK_DEFAULTS/TASK_FAILOVER. Both fail over to the other
model, never to a third provider, per product requirement.

External API calls (PubMed, Google Books, YouTube) use plain `requests`,
matching the dependency-light style of app/ai_router.py - no extra SDKs.
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import requests

from . import ai_router

DEFAULT_TIMEOUT = 8  # seconds - these calls sit inside a synchronous Flask request

ANALYSIS_SCHEMA = (
    '{"treatmentHistory":"string","treatmentSuccessRate":"string",'
    '"diseaseVsNormal":"string","patientImpact":"string",'
    '"sideEffects":["..."],"resistanceOrPriorFailures":"string",'
    '"comorbiditiesAndPolypharmacy":"string","disclaimer":"string"}'
)

ANALYSIS_KEYS = [
    "treatmentHistory", "treatmentSuccessRate", "diseaseVsNormal", "patientImpact",
    "sideEffects", "resistanceOrPriorFailures", "comorbiditiesAndPolypharmacy", "disclaimer",
]

_AUDIENCE_INSTRUCTIONS = {
    "clinical": (
        "Audience: the treating DOCTOR. Use precise clinical/technical language, "
        "assume medical training, reference mechanisms and guideline-level reasoning."
    ),
    "patient": (
        "Audience: the PATIENT. Use plain, reassuring, 6th-8th grade reading level language. "
        "Avoid jargon; if a medical term is necessary, briefly explain it in parentheses."
    ),
    "student": (
        "Audience: a MEDICAL STUDENT. Frame this as a teaching case - explain the clinical "
        "reasoning behind why this treatment was chosen, not just what was done."
    ),
}

_DISCLAIMER = (
    "This is AI-generated educational/decision-support content, not a medical diagnosis. "
    "Always confirm with a licensed clinician."
)


def _mock_analysis(diagnosis: str, reason: str) -> Dict[str, Any]:
    return {
        "treatmentHistory": f"AI analysis unavailable ({reason}). Configure ANTHROPIC_API_KEY or GEMINI_API_KEY to enable live analysis for '{diagnosis}'.",
        "treatmentSuccessRate": "Not available - AI provider unreachable.",
        "diseaseVsNormal": "Not available - AI provider unreachable.",
        "patientImpact": "Not available - AI provider unreachable.",
        "sideEffects": [],
        "resistanceOrPriorFailures": "Not available - AI provider unreachable.",
        "comorbiditiesAndPolypharmacy": "Not available - AI provider unreachable.",
        "disclaimer": _DISCLAIMER,
        "mode": "mock",
    }


def analyze_diagnosis(diagnosis: str, context: str = "", *, audience: str = "clinical",
                       prefer: Optional[str] = None) -> Dict[str, Any]:
    """Deep clinical analysis of a diagnosis/report, framed for the given audience.

    audience: "clinical" (doctor) | "patient" | "student"
    """
    diagnosis = (diagnosis or "").strip() or "Unspecified condition"
    audience_instr = _AUDIENCE_INSTRUCTIONS.get(audience, _AUDIENCE_INSTRUCTIONS["clinical"])

    system_prompt = (
        "You are MEDORA's clinical report intelligence engine. Given a diagnosis and "
        "supporting report context, return ONLY valid JSON with exactly these keys: "
        "treatmentHistory (what treatment/medication has been used and how), "
        "treatmentSuccessRate (approximate success rate / efficacy of the treatment and "
        "medication, with the usual clinical range if the exact patient rate is unknown), "
        "diseaseVsNormal (how this disease/condition differs from a normal healthy state), "
        "patientImpact (how the condition is impacting the patient day-to-day), "
        "sideEffects (array of strings - side effects of the treatment/medication), "
        "resistanceOrPriorFailures (whether the patient appears resistant/immune to other "
        "treatments or medicines, or has had prior treatment failures - say 'None noted' if "
        "the context gives no evidence either way), "
        "comorbiditiesAndPolypharmacy (other diseases the patient has or medications they are "
        "taking, and any interactions worth flagging), "
        "disclaimer (a short medical disclaimer). "
        f"{audience_instr} Be concise but specific - 1-3 sentences per field."
    )
    prompt = (
        f"Diagnosis/condition: {diagnosis}\n"
        f"Report context: {context or '(no additional report context provided)'}\n\n"
        "Return the JSON object now."
    )

    try:
        res = ai_router.generate(
            prompt, system_prompt,
            task="report_analysis", prefer=prefer,
            want_json=True, json_schema_hint=ANALYSIS_SCHEMA,
            temperature=0.2, max_tokens=1400,
        )
        parsed = res.json
        if not parsed:
            raise ValueError("Empty/unparseable JSON response")
        for key in ANALYSIS_KEYS:
            parsed.setdefault(key, "" if key not in ("sideEffects",) else [])
        parsed["mode"] = res.provider
        parsed["audience"] = audience
        parsed["generatedAt"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return parsed
    except Exception as e:  # noqa: BLE001
        fallback = _mock_analysis(diagnosis, str(e)[:120])
        fallback["audience"] = audience
        fallback["generatedAt"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return fallback


# ---------------------------------------------------------------------------
# Study material - real external APIs, no key required for PubMed/Google Books
# ---------------------------------------------------------------------------

def _pubmed_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    try:
        search = requests.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            params={"db": "pubmed", "term": query, "retmode": "json", "retmax": max_results},
            timeout=DEFAULT_TIMEOUT,
        )
        search.raise_for_status()
        ids = search.json().get("esearchresult", {}).get("idlist", [])
        if not ids:
            return []
        summary = requests.get(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
            params={"db": "pubmed", "id": ",".join(ids), "retmode": "json"},
            timeout=DEFAULT_TIMEOUT,
        )
        summary.raise_for_status()
        result = summary.json().get("result", {})
        papers = []
        for pid in ids:
            item = result.get(pid)
            if not item:
                continue
            authors = ", ".join(a.get("name", "") for a in item.get("authors", [])[:3] if a.get("name"))
            papers.append({
                "title": item.get("title", "").strip() or "Untitled",
                "authors": authors,
                "journal": item.get("fulljournalname", ""),
                "pubDate": item.get("pubdate", ""),
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pid}/",
                "source": "pubmed",
            })
        return papers
    except Exception:  # noqa: BLE001
        return []


def _europe_pmc_search(query: str, max_results: int = 4) -> List[Dict[str, Any]]:
    try:
        resp = requests.get(
            "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
            params={"query": query, "format": "json", "pageSize": max_results},
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        hits = resp.json().get("resultList", {}).get("result", []) or []
        papers = []
        for h in hits:
            pmid = h.get("pmid")
            url = (f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid
                   else f"https://europepmc.org/article/{h.get('source','MED')}/{h.get('id','')}")
            papers.append({
                "title": (h.get("title") or "Untitled").strip(),
                "authors": h.get("authorString", ""),
                "journal": h.get("journalTitle", ""),
                "pubDate": str(h.get("pubYear", "")),
                "url": url,
                "source": "europe_pmc",
            })
        return papers
    except Exception:  # noqa: BLE001
        return []


def _semantic_scholar_search(query: str, max_results: int = 4) -> List[Dict[str, Any]]:
    try:
        resp = requests.get(
            "https://api.semanticscholar.org/graph/v1/paper/search",
            params={"query": query, "limit": max_results,
                    "fields": "title,authors,year,venue,url"},
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        hits = resp.json().get("data", []) or []
        papers = []
        for h in hits:
            authors = ", ".join(a.get("name", "") for a in (h.get("authors") or [])[:3])
            papers.append({
                "title": (h.get("title") or "Untitled").strip(),
                "authors": authors,
                "journal": h.get("venue", ""),
                "pubDate": str(h.get("year", "")),
                "url": h.get("url", ""),
                "source": "semantic_scholar",
            })
        return papers
    except Exception:  # noqa: BLE001
        return []


def _merge_papers(*paper_lists: List[Dict[str, Any]], cap: int = 8) -> List[Dict[str, Any]]:
    """Interleave results from multiple sources, deduping by normalized title."""
    seen, merged = set(), []
    queues = [list(pl) for pl in paper_lists if pl]
    while queues and len(merged) < cap:
        for q in list(queues):
            if not q:
                queues.remove(q)
                continue
            p = q.pop(0)
            key = "".join(ch for ch in p.get("title", "").lower() if ch.isalnum())[:80]
            if key and key not in seen:
                seen.add(key)
                merged.append(p)
            if len(merged) >= cap:
                break
    return merged


def _google_books_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    try:
        params = {"q": f"{query} medical textbook", "maxResults": max_results}
        # Keyless Google Books shares a public quota that often runs dry (429);
        # an optional key lifts it. Open Library below covers the gap otherwise.
        api_key = os.getenv("GOOGLE_BOOKS_API_KEY", "").strip()
        if api_key:
            params["key"] = api_key
        resp = requests.get(
            "https://www.googleapis.com/books/v1/volumes",
            params=params,
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        items = resp.json().get("items", []) or []
        books = []
        for item in items:
            info = item.get("volumeInfo", {})
            links = info.get("imageLinks", {}) or {}
            books.append({
                "title": info.get("title", "Untitled"),
                "authors": ", ".join(info.get("authors", []) or []),
                "url": info.get("infoLink") or info.get("previewLink") or "",
                "thumbnail": links.get("thumbnail", ""),
                "source": "google_books",
            })
        return books
    except Exception:  # noqa: BLE001
        return []


def _openlibrary_books_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """Open Library - free, keyless, and reliable; used when Google Books'
    shared anonymous quota is exhausted."""
    try:
        resp = requests.get(
            "https://openlibrary.org/search.json",
            params={"q": query, "limit": max_results,
                    "fields": "title,author_name,first_publish_year,key,cover_i"},
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        docs = resp.json().get("docs", []) or []
        books = []
        for d in docs:
            key = d.get("key", "")
            cover = d.get("cover_i")
            books.append({
                "title": (d.get("title") or "Untitled").strip(),
                "authors": ", ".join((d.get("author_name") or [])[:3]),
                "url": f"https://openlibrary.org{key}" if key else "",
                "thumbnail": f"https://covers.openlibrary.org/b/id/{cover}-S.jpg" if cover else "",
                "source": "open_library",
            })
        return books
    except Exception:  # noqa: BLE001
        return []


def _youtube_search(query: str, max_results: int = 5) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        return [], "YouTube API key not configured yet"
    try:
        resp = requests.get(
            "https://www.googleapis.com/youtube/v3/search",
            params={
                "part": "snippet", "q": query, "type": "video",
                "maxResults": max_results, "key": api_key, "safeSearch": "strict",
            },
            timeout=DEFAULT_TIMEOUT,
        )
        resp.raise_for_status()
        items = resp.json().get("items", []) or []
        videos = []
        for item in items:
            vid = item.get("id", {}).get("videoId")
            snippet = item.get("snippet", {})
            if not vid:
                continue
            thumbs = snippet.get("thumbnails", {}) or {}
            videos.append({
                "title": snippet.get("title", "Untitled"),
                "url": f"https://www.youtube.com/watch?v={vid}",
                "channel": snippet.get("channelTitle", ""),
                "thumbnail": (thumbs.get("default") or {}).get("url", ""),
                "source": "youtube",
            })
        return videos, None
    except Exception:  # noqa: BLE001
        return [], "YouTube search failed, try again later"


def fetch_study_material(diagnosis: str, category: str = "", *,
                          prefer: Optional[str] = None) -> Dict[str, Any]:
    """Real-API-backed study material for a diagnosis, supplemented by a
    Gemini-curated summary. Each external source fails independently -
    one API being down never blanks out the others."""
    query = (diagnosis or category or "general medicine").strip()

    papers = _merge_papers(
        _pubmed_search(query),
        _europe_pmc_search(query),
        _semantic_scholar_search(query),
    )
    books = _google_books_search(query)
    if not books:
        books = _openlibrary_books_search(query)
    videos, videos_note = _youtube_search(query)

    need_book_suggestions = not books
    summary_prompt = (
        f"In 3-5 sentences, summarize the key study points a learner should know about: {query}."
        + (
            "\n\nAlso suggest 2-3 well-known medical textbooks or reference books on this topic, "
            "each on its own line prefixed with 'BOOK: Title by Author'."
            if need_book_suggestions else ""
        )
    )
    study_summary = ""
    summary_source = "fallback"
    try:
        res = ai_router.generate(
            summary_prompt,
            "You are a concise, accurate medical education assistant. For educational use only.",
            task="study_material", prefer=prefer, temperature=0.3, max_tokens=500,
        )
        raw = res.text
        summary_lines, suggested_books = [], []
        for line in raw.splitlines():
            stripped = line.strip()
            if stripped.upper().startswith("BOOK:"):
                title_author = stripped[5:].strip()
                if title_author:
                    suggested_books.append({
                        "title": title_author, "authors": "", "url": "", "thumbnail": "",
                        "source": "ai_suggested",
                    })
            elif stripped:
                summary_lines.append(stripped)
        study_summary = " ".join(summary_lines).strip() or raw.strip()
        summary_source = res.provider
        if need_book_suggestions and suggested_books:
            books = suggested_books
    except Exception:  # noqa: BLE001
        study_summary = f"Study summary unavailable right now for '{query}'. Try again shortly."
        summary_source = "fallback"

    return {
        "diagnosis": diagnosis,
        "papers": papers,
        "books": books,
        "videos": videos,
        "videosNote": videos_note,
        "studySummary": study_summary,
        "summarySource": summary_source,
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def get_full_report_intelligence(diagnosis: str, context: str = "", category: str = "",
                                  *, audience: str = "clinical",
                                  prefer_analysis: Optional[str] = None,
                                  prefer_study: Optional[str] = None) -> Dict[str, Any]:
    """Single call site combining deep analysis + study material - used by
    every dashboard so there's one shared engine, three framings."""
    return {
        "analysis": analyze_diagnosis(diagnosis, context, audience=audience, prefer=prefer_analysis),
        "studyMaterial": fetch_study_material(diagnosis, category, prefer=prefer_study),
    }
