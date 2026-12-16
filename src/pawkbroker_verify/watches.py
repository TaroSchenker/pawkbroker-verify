"""Offline vintage watch serial reference decoders (Rolex, Omega, Seiko)."""

from __future__ import annotations

import datetime as _dt
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .coins import DISCLAIMER
from .bags import MONTHS


def _norm_serial(text: str) -> str:
    if not isinstance(text, str) or len(text) > 64:
        raise ValueError("Serial must be a string up to 64 characters.")
    return re.sub(r"[\s.,\-–/]", "", text.upper())


def _year_from_starts(starts: Sequence[Tuple[int, int]], serial: int) -> Optional[int]:
    found: Optional[int] = None
    for year, start in starts:
        if start <= serial and (found is None or year > found):
            found = year
    return found


def _years_in_run(end_year: int, starts: Sequence[Tuple[int, int]], serial: int) -> Optional[Tuple[int, int]]:
    y_from = _year_from_starts(starts, serial)
    if y_from is None:
        return None
    later = [y for y, _ in starts if y > y_from]
    y_to = min(later) - 1 if later else end_year
    return (y_from, max(y_from, y_to))


def _fmt_years(y_from: int, y_to: Optional[int] = None) -> str:
    if y_to is None:
        return f"{y_from} or later"
    return str(y_from) if y_from == y_to else f"{y_from} to {y_to}"


# --- Rolex ---
ROLEX_CHARTS = (
    {
        "name": "Bob's Watches",
        "first_run": (1953, (
            (1926, 1), (1927, 20190), (1928, 23969), (1930, 23186), (1932, 29132), (1933, 29562),
            (1934, 30823), (1935, 34336), (1936, 36856), (1937, 40920), (1938, 43739), (1939, 71224),
            (1940, 99775), (1941, 106047), (1942, 143509), (1943, 230878), (1944, 269561), (1945, 302459),
            (1946, 367946), (1947, 529163), (1948, 628840), (1951, 709249), (1952, 726639), (1953, 855726),
        )),
        "second_run": (1987, (
            (1954, 23000), (1955, 97000), (1956, 133061), (1957, 224000), (1958, 328000), (1959, 399453),
            (1960, 516000), (1961, 643153), (1962, 744000), (1963, 824000), (1964, 1008889), (1965, 1100000),
            (1966, 1200000), (1967, 1538435), (1968, 1752000), (1969, 1900000), (1970, 2241882), (1971, 2589295),
            (1972, 2890459), (1973, 3200268), (1974, 3567927), (1975, 3862196), (1976, 4115299), (1977, 5008000),
            (1978, 5000000), (1979, 5737030), (1980, 6434000), (1981, 6520870), (1982, 7100000), (1983, 7400000),
            (1984, 8070022), (1985, 8614000), (1986, 8900000), (1987, 9400000),
        )),
    },
    {
        "name": "Rolex Forums reference chart",
        "first_run": (1954, (
            (1925, 20000), (1927, 21691), (1928, 24747), (1930, 28290), (1932, 29312), (1933, 29993),
            (1934, 30823), (1935, 35365), (1936, 37596), (1937, 40920), (1938, 43739), (1939, 71224),
            (1940, 99775), (1941, 106047), (1942, 143509), (1943, 230878), (1944, 269561), (1945, 302459),
            (1946, 387216), (1947, 529163), (1948, 628840), (1951, 710776), (1952, 840396), (1953, 929426),
        )),
        "second_run": (1987, (
            (1955, 100001), (1956, 139400), (1957, 321884), (1958, 360171), (1959, 399000), (1960, 511687),
            (1961, 646900), (1962, 763663), (1963, 950000), (1964, 985015), (1965, 1259699), (1966, 1289727),
            (1967, 1554000), (1968, 2426800), (1969, 2060000), (1970, 2504211), (1973, 3741300), (1974, 4004200),
            (1975, 4267100), (1977, 5000800), (1978, 5482000), (1979, 5952834), (1980, 6434000), (1981, 6594000),
            (1982, 7129351), (1983, 7862000), (1984, 8338000), (1985, 8614000), (1986, 9290000),
        )),
    },
)

ROLEX_LETTERS: Dict[str, Dict[str, Any]] = {
    "R": {"bobs": (1987, 1988), "trf": (1987, 1989), "across": (1987, 1989)},
    "L": {"bobs": (1989, 1989), "trf": (1988, 1990), "across": (1988, 1990)},
    "E": {"bobs": (1990, 1990), "trf": (1990, 1992), "across": (1990, 1992)},
    "X": {"bobs": (1991, 1991), "trf": (1991, 1993), "across": (1991, 1993)},
    "N": {"bobs": (1991, 1991), "trf": (1992, 1993), "across": (1991, 1993)},
    "C": {"bobs": (1992, 1992), "trf": (1992, 1994), "across": (1992, 1994)},
    "S": {"bobs": (1993, 1994), "trf": (1993, 1995), "across": (1993, 1995)},
    "W": {"bobs": (1995, 1995), "trf": (1994, 1997), "across": (1994, 1998)},
    "T": {"bobs": (1996, 1996), "trf": (1996, 1999), "across": (1995, 1999)},
    "U": {"bobs": (1997, 1998), "trf": (1996, 1999), "across": (1996, 1999)},
    "A": {"bobs": (1999, 1999), "trf": (1997, 2000), "across": (1997, 2000)},
    "P": {"bobs": (2000, 2000), "trf": (2000, 2002), "across": (1999, 2002)},
    "K": {"bobs": (2000, 2001), "trf": (2001, 2003), "across": (2000, 2003)},
    "Y": {"bobs": (2001, 2002), "trf": (2002, 2004), "across": (2001, 2004)},
    "F": {"bobs": (2003, 2005), "trf": (2003, 2006), "across": (2003, 2006)},
    "D": {"bobs": (2005, 2006), "trf": (2004, 2007), "across": (2004, 2007)},
    "Z": {"bobs": (2006, 2007), "trf": (2006, 2009), "across": (2006, 2009)},
    "M": {"bobs": (2007, 2008), "trf": (2007, None), "across": (2007, 2009)},
    "V": {"bobs": (2008, 2009), "trf": (2008, None), "across": (2008, 2009)},
    "G": {"bobs": (2010, 2010), "trf": (2010, None), "across": (2009, 2010)},
}


def decode_rolex(text: str) -> Dict[str, Any]:
    serial = _norm_serial(text)
    source_note = "Rolex publishes no serial table; these estimates come from dealer and collector charts that can differ."
    sale_note = "Warranty card dates show retail sale date, which can trail production by a year or more."

    if re.match(r"^\d{3,7}$", serial) and int(serial) <= 9_999_999:
        n = int(serial)
        readings: List[Dict[str, Any]] = []

        def _run(label: str, key: str) -> Optional[Dict[str, Any]]:
            dated = [(c["name"], _years_in_run(c[key][0], c[key][1], n)) for c in ROLEX_CHARTS]
            found = [y for _, y in dated if y is not None]
            if not found:
                return None
            return {
                "label": label,
                "from": min(y[0] for y in found),
                "to": max(y[1] for y in found),
                "checks": [
                    f"{name}: {_fmt_years(y[0], y[1])}" if y else f"{name}: no figure for this number"
                    for name, y in dated
                ],
            }

        before = _run("If numbered before the 1950s restart", "first_run") if n <= 999_999 else None
        after = _run("If numbered after the restart" if before else "From the charts", "second_run")
        for r in (before, after):
            if r is not None:
                readings.append(r)
        if not readings:
            return {"brand": "rolex", "status": "unreadable", "message": "No chart lists a Rolex serial this low.", "disclaimer": DISCLAIMER}
        notes = [source_note]
        if len(readings) > 1:
            notes.append("Rolex reached 999,999 around 1953-1954 and restarted counting; use case style and case-back quarter stamps to separate runs.")
        if n <= 999_999:
            notes.append("Confirm this is the serial at 6 o'clock, not the reference number at 12 o'clock.")
        notes.append(sale_note)
        return {"brand": "rolex", "status": "dated", "readings": readings, "notes": notes, "disclaimer": DISCLAIMER}

    m = re.match(r"^([A-Z])\d{6}$", serial)
    if m:
        letter = m.group(1)
        row = ROLEX_LETTERS.get(letter)
        if not row:
            return {"brand": "rolex", "status": "unreadable", "message": f"Rolex did not start 7-character serials with {letter}.", "disclaimer": DISCLAIMER}
        notes = [source_note, "Rolex used overlapping letter prefixes and did not change on January 1."]
        if letter == "G":
            notes.append("Random 8-character serials appeared alongside G serials in 2010.")
        notes.append(sale_note)
        return {
            "brand": "rolex",
            "status": "dated",
            "readings": [{
                "label": f"Serial starting with {letter}",
                "from": row["across"][0],
                "to": row["across"][1],
                "checks": [
                    f"Bob's Watches: {_fmt_years(*row['bobs'])}",
                    f"Rolex Forums reference chart: {_fmt_years(*row['trf'])}",
                    f"Across eight compared charts: {_fmt_years(*row['across'])}",
                ],
            }],
            "notes": notes,
            "disclaimer": DISCLAIMER,
        }

    if re.match(r"^\d{4,6}[A-Z]{1,4}$", serial):
        return {
            "brand": "rolex",
            "status": "unreadable",
            "message": "Looks like a Rolex reference/model number (engraved at 12 o'clock), not a production serial.",
            "disclaimer": DISCLAIMER,
        }

    if re.match(r"^[A-Z0-9]{8}$", serial):
        return {
            "brand": "rolex",
            "status": "undatable",
            "message": "Eight mixed alphanumeric characters is a random Rolex serial (introduced 2010-2011), which encodes no year.",
            "notes": ["Check the dated warranty card or Rolex service papers instead.", source_note],
            "disclaimer": DISCLAIMER,
        }

    return {
        "brand": "rolex",
        "status": "unreadable",
        "message": "Expected up to 7 digits (pre-1987), 1 letter + 6 digits (1987-2010), or 8 mixed alphanumeric characters (2010+).",
        "disclaimer": DISCLAIMER,
    }


# --- Omega ---
OMEGA_MOVEMENT_YEARS: Tuple[Optional[int], ...] = (
    1894, 1902, 1906, 1910, 1915, 1923, 1930, 1934, 1936, 1944,
    1947, 1950, 1952, 1954, 1956, 1958, 1959, 1961, 1962, 1963,
    1964, 1965, 1966, 1966, 1967, 1968, 1968, 1969, 1969, 1969,
    1969, 1970, 1971, 1972, 1972, 1973, 1973, 1974, 1975, 1977,
    1978, 1979, 1979, 1980, 1982, 1984, 1984, 1985, 1986, 1986,
    1989, None, 1991, 1993, 1995, 1998, 2000, 2002, 2004, 1996,
    1995, None, None, None, None, 2000, 2001, 2000, 2001, 2001,
    2002, 2002, 2003, 2003, 2004, 2004, 2005, 2005, 2006, 2006,
)
OMEGA_CASE_YEARS: Tuple[Optional[int], ...] = (1894, None, 1902, 1907, 1913, 1918, 1925, 1929, 1935, 1943)
OMEGA_MISPRINTS = {7: 1920, 9: 1926}


def _next_year(years: Sequence[Optional[int]], idx: int) -> Optional[int]:
    for y in years[idx + 1:]:
        if y is not None:
            return y
    return None


def decode_omega(text: str, place: str = "movement") -> Dict[str, Any]:
    pl = place.strip().lower()
    if pl not in ("movement", "case"):
        raise ValueError("Omega place must be 'movement' or 'case'.")
    serial = _norm_serial(text)
    made_note = "Serials date movement production, not retail delivery."
    if re.match(r"^\d{7,8}$", serial):
        n = int(serial)
        if n < 1_000_000:
            return {"brand": "omega", "status": "unreadable", "message": "Omega's table starts at 1,000,000 (1894).", "disclaimer": DISCLAIMER}
        idx = (n // 1_000_000) - 1
        if pl == "case":
            if idx >= len(OMEGA_CASE_YEARS):
                return {"brand": "omega", "status": "undatable", "message": "Omega's case-number table stops at 10,000,000 (1943); use the movement serial.", "disclaimer": DISCLAIMER}
            y_from = OMEGA_CASE_YEARS[idx]
            if y_from is None:
                return {"brand": "omega", "status": "unreadable", "message": f"Omega lists case numbers from {(idx+1)*1_000_000:,} as unused.", "disclaimer": DISCLAIMER}
            y_to = _next_year(OMEGA_CASE_YEARS, idx)
            return {
                "brand": "omega",
                "status": "dated",
                "readings": [{"label": "From Omega's case number table", "from": y_from, "to": y_to, "checks": [f"Omega, A Journey through Time (2007): case numbers from {(idx+1)*1_000_000:,} first used in {y_from}"]}],
                "notes": ["Case numbers are a separate series from movement numbers.", made_note],
                "disclaimer": DISCLAIMER,
            }
        if idx >= len(OMEGA_MOVEMENT_YEARS):
            return {
                "brand": "omega",
                "status": "undatable",
                "message": "Omega's published table stops at 80,000,000 (2006). Since March 1, 2007 Omega serials no longer follow production year.",
                "notes": ["Use the warranty card date for post-2006 Omega watches."],
                "disclaimer": DISCLAIMER,
            }
        y_from = OMEGA_MOVEMENT_YEARS[idx]
        if y_from is None:
            return {"brand": "omega", "status": "unreadable", "message": f"Omega's table lists {(idx+1)*1_000_000:,} as unused.", "disclaimer": DISCLAIMER}
        million = idx + 1
        y_to = None if million >= 57 else _next_year(OMEGA_MOVEMENT_YEARS, idx)
        notes: List[str] = []
        if million in OMEGA_MISPRINTS:
            notes.append(f"Omega's printed table lists {OMEGA_MISPRINTS[million]} for {million*1_000_000:,}; collectors read it as a misprint for {y_from}.")
        if 14 <= million < 50:
            notes.append("Speedmaster and chronograph calibres (321, 861, 1861) used separate number ranges.")
        if million >= 57:
            notes.append("From 1995/57M Omega issued parallel calibre blocks; the year is when that block began.")
        notes.append(made_note)
        return {
            "brand": "omega",
            "status": "dated",
            "readings": [{
                "label": "From Omega's published movement table",
                "from": y_from,
                "to": y_to,
                "checks": [f"Omega, A Journey through Time (2007): numbers from {million*1_000_000:,} first used in {y_from}"],
            }],
            "notes": notes,
            "disclaimer": DISCLAIMER,
        }
    if re.match(r"^[A-Z0-9]{7}$", serial):
        return {"brand": "omega", "status": "undatable", "message": "Seven-character alphanumeric serials are modern Omega warranty-card numbers with no public year chart.", "disclaimer": DISCLAIMER}
    return {"brand": "omega", "status": "unreadable", "message": "Expected a 7- or 8-digit Omega movement/case serial.", "disclaimer": DISCLAIMER}


# --- Seiko ---
SEIKO_MONTH_CODES = {
    "1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 6, "7": 7, "8": 8, "9": 9,
    "0": 10, "O": 10, "N": 11, "D": 12,
}


def decode_seiko(text: str, today: Optional[_dt.date] = None) -> Dict[str, Any]:
    ref_day = today or _dt.date.today()
    if re.match(r"^\s*[0-9A-Z]{4}\s*-\s*[0-9A-Z]{3,4}\s*$", text, re.IGNORECASE):
        return {
            "brand": "seiko",
            "status": "unreadable",
            "message": "That is a Seiko caliber-case code (e.g. 6309-7040), not the 6- or 7-character serial number.",
            "disclaimer": DISCLAIMER,
        }
    serial = _norm_serial(text)
    m = re.match(r"^(\d)([0-9OND])(\d{4,5})$", serial)
    if not m:
        return {
            "brand": "seiko",
            "status": "unreadable",
            "message": "Expected a 6-character (or 1960s 7-digit) Seiko serial: year digit, month char (1-9, 0/O, N, D), then 4-5 digits.",
            "disclaimer": DISCLAIMER,
        }
    digit = int(m.group(1))
    month = SEIKO_MONTH_CODES[m.group(2)]
    m_name = MONTHS[month - 1]
    seven = len(m.group(3)) == 5
    first_yr, last_yr = (1960, 1969) if seven else (1966, ref_day.year)
    years = [
        y for y in range(first_yr, last_yr + 1)
        if y % 10 == digit and not (y == ref_day.year and month > ref_day.month)
    ]
    if not years:
        return {"brand": "seiko", "status": "unreadable", "message": "Candidate date has not occurred yet; check the first two characters.", "disclaimer": DISCLAIMER}
    years_str = str(years[0]) if len(years) == 1 else f"{', '.join(map(str, years[:-1]))} or {years[-1]}"
    return {
        "brand": "seiko",
        "status": "dated",
        "readings": [{
            "label": "Seven-digit 1960s serial" if seven else f"{m_name} of a year ending in {digit}",
            "from": years[0],
            "to": years[-1],
            "when": f"{m_name} {years_str}",
            "candidate_years": years,
        }],
        "notes": [
            "Seven-digit serials are from the 1960s." if seven else "Use the 4-character caliber code on the case back to pick the exact decade.",
            "Post-2019 Seiko 5 Sports watches and numbered limited editions do not follow this dating rule.",
        ],
        "disclaimer": DISCLAIMER,
    }


def decode_watch_serial(
    brand: str,
    serial: str,
    place: str = "movement",
    today: Optional[_dt.date] = None,
) -> Dict[str, Any]:
    """Dispatch to Rolex, Omega, or Seiko serial decoder."""
    b = brand.strip().lower()
    if b == "rolex":
        return decode_rolex(serial)
    if b == "omega":
        return decode_omega(serial, place=place)
    if b == "seiko":
        return decode_seiko(serial, today=today)
    raise ValueError(f"Unsupported watch brand '{brand}'. Supported: rolex, omega, seiko.")
