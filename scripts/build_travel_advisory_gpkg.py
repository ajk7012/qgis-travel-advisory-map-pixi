from __future__ import annotations

import datetime as dt
import html as html_lib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LOCAL_GDAL_DATA = ROOT / ".pixi" / "envs" / "default" / "Library" / "share" / "gdal"
if LOCAL_GDAL_DATA.exists():
    os.environ.setdefault("GDAL_DATA", str(LOCAL_GDAL_DATA))

import geopandas as gpd
import pandas as pd
import pycountry
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
from rapidfuzz import fuzz, process


RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; qgis-travel-advisory-map/1.1; +https://example.local)"
}


def make_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


SESSION = make_session()

COUNTRIES_URL = "https://naciscdn.org/naturalearth/110m/cultural/ne_110m_admin_0_countries.zip"

# These URLs can change over time. If one breaks, update the constant here.
US_ADVISORIES_URL = "https://travel.state.gov/content/travel/en/traveladvisories/traveladvisories.html"
US_XML_URL = "https://travel.state.gov/_res/rss/TAsTWs.xml#.html"
CANADA_INDEX_URL = "https://travel.gc.ca/travelling/advisories"


LEVEL_MAP_COMMON = {
    "exercise normal safety precautions": 1,
    "take normal security precautions": 1,
    "exercise a high degree of caution": 2,
    "exercise increased caution": 2,
    "avoid non-essential travel": 3,
    "reconsider your need to travel": 3,
    "reconsider travel": 3,
    "avoid all travel": 4,
    "do not travel": 4,
}

NAME_ALIASES = {
    "united states of america": "United States",
    "usa": "United States",
    "u.s.": "United States",
    "russia": "Russian Federation",
    "south korea": "Korea, Republic of",
    "north korea": "Korea, Democratic People's Republic of",
    "czechia": "Czech Republic",
    "turkiye": "Türkiye",
    "türkiye": "Türkiye",
    "ivory coast": "Côte d'Ivoire",
    "cote d'ivoire": "Côte d'Ivoire",
    "democratic republic of congo": "Congo, The Democratic Republic of the",
    "dr congo": "Congo, The Democratic Republic of the",
    "republic of congo": "Congo",
    "laos": "Lao People's Democratic Republic",
    "moldova": "Moldova, Republic of",
    "bolivia": "Bolivia, Plurinational State of",
    "venezuela": "Venezuela, Bolivarian Republic of",
    "iran": "Iran, Islamic Republic of",
    "syria": "Syrian Arab Republic",
    "tanzania": "Tanzania, United Republic of",
    "vietnam": "Viet Nam",
    "palestine": "Palestine, State of",
    "cape verde": "Cabo Verde",
    "brunei": "Brunei Darussalam",
}

NAME_ALIASES.update({
    "burma": "Myanmar",
    "cote d ivoire": "Côte d'Ivoire",
    "czech republic": "Czech Republic",
    "democratic republic of the congo": "Congo, The Democratic Republic of the",
    "congo-brazzaville": "Congo",
    "kingdom of denmark": "Denmark",
    "kyrgyz republic": "Kyrgyzstan",
    "south korea republic of korea": "Korea, Republic of",
    "north korea democratic people's republic of korea": "Korea, Democratic People's Republic of",
    "turkey": "Türkiye",
    "north macedonia": "North Macedonia",
})

ISO3_ALIASES = {
    "kosovo": "KOS",
    "palestine": "PSE",
    "palestinian territories": "PSE",
    "west bank and gaza": "PSE",
    "puerto rico": "PRI",
}

MULTI_COUNTRY_ALIASES = {
    "israel, the west bank and gaza": ["ISR", "PSE"],
    "israel, the west bank, and gaza": ["ISR", "PSE"],
}


def now_utc() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalize_text(s: str | None) -> str:
    if not s:
        return ""
    s = html_lib.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def infer_level(label: str | None) -> int | None:
    text = normalize_text(label).lower()
    if not text:
        return None
    m = re.search(r"\blevel\s*([1-4])\b", text)
    if m:
        return int(m.group(1))
    for phrase, level in LEVEL_MAP_COMMON.items():
        if phrase in text:
            return level
    return None


def country_to_iso3(name: str) -> str | None:
    raw = normalize_text(name)
    if not raw:
        return None
    clean = re.sub(r"\(.*?\)", "", raw).strip()
    clean = re.sub(r"^the\s+", "", clean, flags=re.I).strip()
    clean_l = clean.lower()
    if clean_l in ISO3_ALIASES:
        return ISO3_ALIASES[clean_l]
    clean = NAME_ALIASES.get(clean_l, clean)

    try:
        return pycountry.countries.lookup(clean).alpha_3
    except LookupError:
        pass

    candidates = [c.name for c in pycountry.countries]
    match = process.extractOne(clean, candidates, scorer=fuzz.WRatio)
    if match and match[1] >= 88:
        try:
            return pycountry.countries.lookup(match[0]).alpha_3
        except LookupError:
            return None
    return None


def country_to_iso3s(name: str) -> list[str]:
    raw = normalize_text(name)
    clean = re.sub(r"\(.*?\)", "", raw).strip()
    clean_l = re.sub(r"^the\s+", "", clean, flags=re.I).strip().lower()
    if clean_l in MULTI_COUNTRY_ALIASES:
        return MULTI_COUNTRY_ALIASES[clean_l]
    iso3 = country_to_iso3(clean)
    return [iso3] if iso3 else []


def fetch_text(
    url: str,
    cache_name: str,
    force: bool = False,
    timeout: int = 180,
    retry: bool = True,
) -> str:
    path = RAW / cache_name
    if path.exists() and not force:
        return path.read_text(encoding="utf-8", errors="replace")

    client = SESSION if retry else requests
    r = client.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    path.write_text(r.text, encoding="utf-8")
    return r.text


def fetch_json(
    url: str,
    cache_name: str,
    force: bool = False,
    timeout: int = 180,
    retry: bool = True,
) -> Any:
    path = RAW / cache_name
    if path.exists() and not force:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"Cached JSON is invalid, refetching: {path}", file=sys.stderr)
    client = SESSION if retry else requests
    r = client.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def fetch_binary(url: str, cache_name: str, force: bool = False, timeout: int = 180) -> Path:
    path = RAW / cache_name
    if path.exists() and not force:
        return path
    r = SESSION.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    path.write_bytes(r.content)
    return path


def load_countries() -> gpd.GeoDataFrame:
    print("Loading Natural Earth country polygons...")
    countries_zip = fetch_binary(COUNTRIES_URL, "ne_110m_admin_0_countries.zip")
    gdf = gpd.read_file(countries_zip)
    if "ISO_A3" in gdf.columns:
        for col in ("ADM0_A3", "GU_A3", "SOV_A3"):
            if col in gdf.columns:
                gdf["ISO_A3"] = gdf["ISO_A3"].mask(gdf["ISO_A3"].eq("-99"), gdf[col])
    keep = ["ADMIN", "NAME", "ISO_A3", "geometry"]
    gdf = gdf[[c for c in keep if c in gdf.columns]].copy()
    gdf = gdf.rename(columns={"ADMIN": "admin_name"})
    gdf["NAME"] = gdf["NAME"].fillna(gdf["admin_name"])
    return gdf.to_crs("EPSG:4326")


def parse_usa() -> pd.DataFrame:
    print("Parsing U.S. State Department advisory table...")
    try:
        html = fetch_text(US_ADVISORIES_URL, "usa_traveladvisories_index.html")
        soup = BeautifulSoup(html, "lxml")
        rows: list[dict[str, Any]] = []

        for tr in soup.find_all("tr"):
            cells = tr.find_all(["td", "th"])
            if len(cells) < 2:
                continue
            country = normalize_text(cells[0].get_text(" "))
            label = normalize_text(cells[1].get_text(" "))
            if not country or country.lower() in {"destination", "travel advisories by destination"}:
                continue
            level = infer_level(label)
            if level is None:
                continue

            date_issued = normalize_text(cells[3].get_text(" ")) if len(cells) > 3 else ""
            link_el = cells[0].find("a", href=True)
            link = ""
            if link_el:
                href = link_el["href"]
                link = href if href.startswith("http") else "https://travel.state.gov" + href

            for iso3 in country_to_iso3s(country):
                rows.append({
                    "ISO_A3": iso3,
                    "usa_level": level,
                    "usa_label": label,
                    "usa_url": link,
                    "usa_updated": date_issued,
                })

        df = pd.DataFrame(rows)
        if not df.empty:
            return df.drop_duplicates("ISO_A3")
        print("  U.S. advisory table had no parsed rows; falling back to RSS XML", file=sys.stderr)
    except Exception as e:
        print(f"  U.S. advisory table failed; falling back to RSS XML: {e}", file=sys.stderr)

    print("Parsing U.S. State Department advisory XML fallback...")
    xml = fetch_text(US_XML_URL, "usa_traveladvisory.xml")
    root = ET.fromstring(xml.encode("utf-8"))

    rows: list[dict[str, Any]] = []
    for item in root.findall(".//item"):
        data = {child.tag.lower(): normalize_text(child.text) for child in item}
        title = data.get("title", "")
        link = data.get("link", "")
        updated = data.get("pubdate", "")
        categories = [
            (child.attrib.get("domain", ""), normalize_text(child.text))
            for child in item
            if child.tag.lower() == "category"
        ]
        threat_label = next((text for domain, text in categories if domain == "Threat-Level"), "")
        country_tag = next((text for domain, text in categories if domain == "Country-Tag"), "")

        country = re.sub(r"\s*travel advisory.*$", "", title, flags=re.I).strip()
        country = re.sub(r"\s*Travel Warning.*$", "", country, flags=re.I).strip()
        if " - " in country:
            country = country.split(" - ")[0].strip()
        # RSS titles can include patterns like "Country Level 2: Exercise Increased Caution"
        country = re.sub(r"\s+Level\s*[1-4].*$", "", country, flags=re.I).strip()

        label = threat_label or title
        level = infer_level(label)

        iso3 = country_to_iso3(country)
        if country_tag:
            try:
                tag_iso3 = pycountry.countries.lookup(country_tag).alpha_3
            except LookupError:
                tag_iso3 = None
            iso3 = iso3 or tag_iso3
        if iso3:
            rows.append({
                "ISO_A3": iso3,
                "usa_level": level,
                "usa_label": label,
                "usa_url": link,
                "usa_updated": updated,
            })

    df = pd.DataFrame(rows)
    return df.drop_duplicates("ISO_A3") if not df.empty else df


def parse_canada(max_pages: int | None = None) -> pd.DataFrame:
    print("Parsing Canada Travel.gc.ca advisories...")
    html = fetch_text(CANADA_INDEX_URL, "canada_advisories_index.html")
    soup = BeautifulSoup(html, "lxml")

    links: list[tuple[str, str, str]] = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        name = normalize_text(a.get_text(" "))
        if not name or "/destinations/" not in href:
            continue
        url = href if href.startswith("http") else "https://travel.gc.ca" + href
        iso3 = country_to_iso3(name)
        if iso3:
            links.append((iso3, name, url))

    rows: list[dict[str, Any]] = []
    for idx, (iso3, name, url) in enumerate(links):
        if max_pages is not None and idx >= max_pages:
            break
        try:
            country_html = fetch_text(url, f"canada_{iso3.lower()}.html")
            page = BeautifulSoup(country_html, "lxml")

            banner = page.select_one("#riskLevelBanner a div")
            label = normalize_text(banner.get_text(" ")) if banner else ""
            label = re.sub(r"\s*\(with regional advisories\)\s*", "", label, flags=re.I)

            if not label:
                for container in page.select(".AdvisoryContainer"):
                    classes = set(container.get("class", []))
                    if "RegionalAdv" in classes:
                        continue
                    heading = normalize_text(container.get_text(" "))
                    label = heading.rsplit(" - ", 1)[-1] if " - " in heading else heading
                    break

            updated_meta = page.find("meta", attrs={"name": "dcterms.modified"})
            updated = normalize_text(updated_meta.get("content")) if updated_meta else ""

            regional_notes = [
                normalize_text(container.get_text(" "))
                for container in page.select(".AdvisoryContainer.RegionalAdv")
            ]
            regional_note = " | ".join(regional_notes)[:1500]

            rows.append({
                "ISO_A3": iso3,
                "canada_level": infer_level(label),
                "canada_label": label,
                "canada_url": url,
                "canada_updated": updated,
                "canada_regional_note": regional_note,
            })
        except Exception as e:
            print(f"  Canada page skipped for {name}: {e}", file=sys.stderr)

    df = pd.DataFrame(rows)
    return df.drop_duplicates("ISO_A3") if not df.empty else df


def make_popup(row: pd.Series) -> str:
    country = row.get("NAME") or row.get("admin_name") or row.get("ISO_A3")
    parts = [f"<h3>{country}</h3>"]
    for src in ["usa", "canada"]:
        level = row.get(f"{src}_level")
        label = row.get(f"{src}_label")
        url = row.get(f"{src}_url")
        updated = row.get(f"{src}_updated")
        note = row.get(f"{src}_regional_note")
        if pd.notna(level) or label:
            parts.append(f"<p><b>{src.upper()}</b><br>")
            parts.append(f"Level: {'' if pd.isna(level) else int(level)}<br>")
            parts.append(f"{label or ''}<br>")
            if updated:
                parts.append(f"Updated: {updated}<br>")
            if note:
                parts.append(f"<i>Regional note:</i> {note}<br>")
            if url:
                parts.append(f"<a href='{url}'>Open source</a>")
            parts.append("</p>")
    return "".join(parts)


def combine() -> gpd.GeoDataFrame:
    countries = load_countries()
    sources = [parse_usa, parse_canada]

    merged = countries.copy()
    for fn in sources:
        try:
            df = fn()
            if not df.empty:
                print(f"  {fn.__name__}: {len(df)} matched rows")
                merged = merged.merge(df, on="ISO_A3", how="left")
            else:
                print(f"  {fn.__name__}: no rows", file=sys.stderr)
        except Exception as e:
            print(f"  {fn.__name__}: skipped ({e})")

    level_cols = ["usa_level", "canada_level"]
    for c in level_cols:
        if c not in merged.columns:
            merged[c] = float("nan")

    numeric = merged[level_cols].apply(pd.to_numeric, errors="coerce")
    merged[level_cols] = numeric
    merged["max_level"] = numeric.max(axis=1, skipna=True)
    merged["min_level"] = numeric.min(axis=1, skipna=True)
    merged["disagreement"] = merged["max_level"] - merged["min_level"]
    merged["sources_count"] = numeric.notna().sum(axis=1)
    merged["last_checked_utc"] = now_utc()
    merged["popup_html"] = merged.apply(make_popup, axis=1)

    # Keep GeoPackage field names sane.
    return merged


def main() -> None:
    out = PROCESSED / "travel_advisories.gpkg"
    gdf = combine()
    print(f"Writing {out}")
    gdf.to_file(out, layer="travel_advisories", driver="GPKG")
    print(f"Done. Countries: {len(gdf)}")
    coverage = gdf["sources_count"].value_counts().sort_index()
    print(f"Countries with at least one source: {int((gdf['sources_count'] > 0).sum())}")
    for count, countries in coverage.items():
        print(f"Countries with {int(count)} source(s): {int(countries)}")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
