"""Compare the manuscript's DOI-bearing records with live Crossref and DataCite metadata."""
import csv
import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen


def normalize(title):
    title = re.sub(r"<[^>]*>", "", title)
    return "".join(c for c in unicodedata.normalize("NFKD", title.casefold())
                   if c.isalnum())


def check(row):
    doi = row["DOI"]
    if doi.startswith(("10.5281/", "10.48550/")):
        with urlopen("https://api.datacite.org/dois/" + doi, timeout=45) as response:
            data = json.load(response)["data"]["attributes"]
        if (data["doi"].casefold() == doi.casefold()
                and any(normalize(t["title"]) == normalize(row["title"]) for t in data["titles"])):
            return "MATCH"
        return "REVIEW " + doi
    with urlopen("https://api.crossref.org/works/" + quote(doi, safe="/"), timeout=45) as response:
        record = json.load(response)["message"]
    title = record["title"][0]
    titles = [title, title + " " + " ".join(record.get("subtitle", []))]
    if (record["DOI"].casefold() == doi.casefold()
            and normalize(row["title"]) in map(normalize, titles)):
        return "MATCH"
    return f"REVIEW {record['DOI']} {title}"


if __name__ == "__main__":
    failures = 0
    with Path(__file__).with_name("doi-audit.csv").open(encoding="utf8") as source:
        for row in csv.DictReader(source):
            if not row["DOI"]:
                continue
            try:
                result = check(row)
            except (OSError, ValueError, KeyError, IndexError) as exc:
                result = f"UNRESOLVED {exc}"
            print(row["key"], row["DOI"], result, flush=True)
            failures += result != "MATCH"
            time.sleep(1)
    raise SystemExit(int(failures > 0))
