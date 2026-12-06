"""Download the abstracts of all paper pairs into data/abstracts/.

The abstracts are the only paper text the LLM sees in Assignment 1. They are
fetched from public APIs (arXiv, medRxiv, Europe PMC) so the input is
reproducible. Run once; the output files are committed to the repo.
"""

import html
import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "abstracts"
HEADERS = {"User-Agent": "course-assignment-abstract-fetcher/1.0"}


def clean(text: str) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return re.sub(r"\s+", " ", text).strip()


def fetch_arxiv(arxiv_id: str) -> tuple[str, str]:
    r = requests.get("https://export.arxiv.org/api/query",
                     params={"id_list": arxiv_id}, headers=HEADERS, timeout=30)
    r.raise_for_status()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = ET.fromstring(r.text).find("a:entry", ns)
    return clean(entry.find("a:title", ns).text), clean(entry.find("a:summary", ns).text)


def fetch_medrxiv(doi: str) -> tuple[str, str]:
    r = requests.get(f"https://api.biorxiv.org/details/medrxiv/{doi}", headers=HEADERS, timeout=30)
    r.raise_for_status()
    item = r.json()["collection"][0]  # version 1 = the version discussed here
    return clean(item["title"]), clean(item["abstract"])


def fetch_europepmc(pmcid: str) -> tuple[str, str]:
    r = requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                     params={"query": f"PMCID:{pmcid}", "resultType": "core", "format": "json"},
                     headers=HEADERS, timeout=30)
    r.raise_for_status()
    item = r.json()["resultList"]["result"][0]
    abstract = re.sub(r"<h4>([^<]+)</h4>", r" \1: ", item["abstractText"])
    return clean(item["title"]), clean(abstract)


FETCHERS = {"arxiv": fetch_arxiv, "medrxiv": fetch_medrxiv, "europepmc": fetch_europepmc}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pairs = json.loads((ROOT / "data" / "pairs.json").read_text(encoding="utf-8"))
    for pair in pairs:
        for side in ("a", "b"):
            src = pair[f"paper_{side}"]
            title, abstract = FETCHERS[src["source"]](src["id"])
            path = OUT / f"{pair['pair_id']}_{side}.txt"
            path.write_text(f"Title: {title}\n\nAbstract: {abstract}\n", encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT)} ({len(abstract)} chars)")
            time.sleep(3)  # arXiv asks for a pause between requests


if __name__ == "__main__":
    main()
