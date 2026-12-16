"""Offline luxury bag date-code & serial format decoders (Louis Vuitton, Chanel, Hermes, Gucci, Coach)."""

from __future__ import annotations

import datetime as _dt
import re
from typing import Any, Dict, List, Optional, Tuple

from .coins import DISCLAIMER

MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)


def _compact(text: str) -> str:
    if not isinstance(text, str) or len(text) > 128:
        raise ValueError("Code must be a string up to 128 characters.")
    return re.sub(r"[\s.,\-–/]", "", text.upper())


def _month_of_week(week: int, year: int) -> str:
    d = _dt.date(year, 1, 1) + _dt.timedelta(days=(week - 1) * 7 + 3)
    return MONTHS[d.month - 1]


def _full_year(two_digits: int, first: int, last: int) -> Optional[int]:
    for y in range(first, last + 1):
        if y % 100 == two_digits:
            return y
    return None


# --- Louis Vuitton ---
LV_LEATHER_COUNTRIES = ("France", "Spain", "Italy", "USA")
LV_FACTORIES: Dict[str, Dict[str, Any]] = {
    "A0": {"place": "France"}, "A1": {"place": "France"}, "A2": {"place": "France"},
    "AA": {"place": "France"}, "AAS": {"place": "Special order", "also": "France"},
    "AH": {"place": "France"}, "AN": {"place": "France"}, "AR": {"place": "France", "also": "Italy"},
    "AS": {"place": "France"}, "BA": {"place": "France", "also": "Italy, Spain"},
    "BC": {"differ": ("Italy", "Spain"), "also": "France"}, "BJ": {"place": "France"},
    "BO": {"place": "Italy"}, "BP": {"place": "Spain"}, "BU": {"place": "France"},
    "CA": {"place": "Spain"}, "CE": {"place": "Italy"}, "CT": {"place": "France"},
    "DI": {"place": "Switzerland", "also": "Italy"},
    "DK": {"place": "Relined or repaired", "also": "France"},
    "DR": {"place": "France", "also": "Italy"}, "DU": {"place": "France"},
    "ET": {"place": "France"}, "FA": {"place": "Switzerland", "also": "Italy"},
    "FC": {"place": "USA"}, "FH": {"differ": ("Italy", "USA")},
    "FL": {"differ": ("France", "USA"), "also": "Italy"}, "FN": {"place": "Italy"},
    "FO": {"place": "Italy"}, "FP": {"place": "Italy"},
    "GI": {"place": "Spain", "also": "Italy"}, "GO": {"place": "Italy"},
    "JJ": {"place": "Spain"}, "LA": {"differ": ("France", "USA")},
    "LB": {"place": "Spain"}, "LM": {"place": "Spain", "also": "France"},
    "LO": {"place": "Spain"}, "LP": {"place": "Germany"},
    "LW": {"differ": ("France", "Spain")}, "MA": {"place": "Italy"},
    "MB": {"place": "France"}, "MI": {"place": "France"},
    "MS": {"place": "France", "also": "Italy"}, "NO": {"place": "France"},
    "NZ": {"place": "Italy"}, "OB": {"place": "Italy"}, "OL": {"place": "Germany"},
    "OS": {"place": "USA"}, "PL": {"place": "Italy"}, "RA": {"place": "France"},
    "RC": {"place": "Italy"}, "RE": {"place": "Italy", "also": "France"},
    "RI": {"place": "France"}, "SA": {"differ": ("France", "Italy")},
    "SD": {"differ": ("France", "USA")}, "SF": {"place": "France"},
    "SL": {"place": "France"}, "SN": {"place": "France"}, "SP": {"place": "France"},
    "SR": {"place": "France"}, "TA": {"place": "France"}, "TD": {"place": "Italy"},
    "TH": {"place": "France", "also": "Italy"}, "TJ": {"place": "France"},
    "TN": {"place": "France"}, "TR": {"place": "France"}, "TS": {"place": "France"},
    "TX": {"place": "USA"}, "UB": {"place": "Spain"}, "VI": {"place": "France"},
    "VX": {"place": "France"},
}
LV_SINGLE_LIST_CODES = frozenset({
    "A3", "AC", "AO", "AX", "BE", "BL", "BM", "BR", "CC", "CL", "CO", "CP",
    "CR", "CV", "CX", "D1", "DA", "DE", "DP", "DT", "EA", "EL", "FD", "FI",
    "FJ", "FK", "FW", "FY", "FZ", "GA", "GM", "GR", "IL", "IS", "IT", "JA",
    "JG", "JH", "LE", "LI", "LK", "LU", "LY", "ML", "MM", "MR", "MT", "MX",
    "ND", "NL", "NQ", "OK", "PT", "RJ", "RM", "RO", "RT", "RX", "SC", "SK",
    "ST", "TB", "TC", "TE", "TY", "US", "VL", "VM", "VS", "VT", "WL",
})

_LV_NOTES = [
    "Everything one workshop made in the same month or week shares a date code, and counterfeits copy real codes.",
    "These readings come from published reseller guides; Louis Vuitton has never published an official date-code table.",
]


def _lv_factory_line(letters: str) -> str:
    fac = LV_FACTORIES.get(letters)
    if not fac:
        if letters in LV_SINGLE_LIST_CODES:
            return f"{letters}: only one factory-list family records this code, so no country is named."
        return f"{letters}: not in published multi-source factory lists."
    also = f" One list gives {fac['also']} instead." if fac.get("also") else ""
    if "differ" in fac:
        a, b = fac["differ"]
        sd = (
            " Three guides say SD meant France before 1995 and the USA after."
            if letters == "SD"
            else ""
        )
        return f"{letters}: factory lists disagree, {a} in some and {b} in others.{also}{sd}"
    place = fac["place"]
    if place == "Special order":
        return f"{letters}: a special order, in most lists.{also}"
    if place == "Relined or repaired":
        return f"{letters}: given to pieces Louis Vuitton relined or repaired."
    return f"{letters}: made in {place}, in two or more independent factory lists.{also}"


def decode_louis_vuitton(text: str) -> Dict[str, Any]:
    code = _compact(text)
    if not code:
        return {"brand": "louis-vuitton", "status": "empty", "message": "Enter a date code such as VI1925.", "disclaimer": DISCLAIMER}
    m = re.match(r"^([A-Z]{2,3})?(\d{3,4})([A-Z]{2,3})?$", code)
    if not m or (m.group(1) and m.group(3)):
        return {
            "brand": "louis-vuitton",
            "status": "unmatched",
            "message": "Does not match Louis Vuitton date-code formats (two letters + four digits from 1990-2021, or 3-4 digits in the 1980s).",
            "notes": ["Items made from about March 2021 use an embedded chip instead of a printed date code."],
            "disclaimer": DISCLAIMER,
        }
    before, digits, after = m.group(1), m.group(2), m.group(3)
    letters = before or after
    if digits[0] == "8":
        year = 1900 + int(digits[:2])
        month = int(digits[2:])
        if 1 <= month <= 12:
            return {
                "brand": "louis-vuitton",
                "status": "read",
                "readings": [{
                    "label": "1980s code with factory letters" if letters else "Early 1980s code",
                    "headline": f"{MONTHS[month - 1]} {year}",
                    "lines": [
                        f"{digits[:2]}: year {year}. {digits[2:]}: {MONTHS[month - 1]}.",
                        _lv_factory_line(letters) if letters else "Early 1980s codes have no factory letters.",
                    ],
                }],
                "notes": list(_LV_NOTES),
                "disclaimer": DISCLAIMER,
            }
    if not before or len(digits) != 4:
        return {
            "brand": "louis-vuitton",
            "status": "unmatched",
            "message": "Codes from 1990 on have two letters followed by four digits, such as VI1925.",
            "notes": ["Digits alone or trailing letters are 1980s codes starting with 8."],
            "disclaimer": DISCLAIMER,
        }
    first = int(digits[0] + digits[2])
    yy = int(digits[1] + digits[3])
    month_year = _full_year(yy, 1990, 2006)
    if month_year is not None:
        if not (1 <= first <= 12):
            return {
                "brand": "louis-vuitton",
                "status": "unmatched",
                "message": f"{digits[0]} and {digits[2]} make {first}, which is not a valid month (1-12) for 1990-2006.",
                "notes": [_LV_NOTES[1]],
                "disclaimer": DISCLAIMER,
            }
        return {
            "brand": "louis-vuitton",
            "status": "read",
            "readings": [{
                "label": "1990 to 2006 code",
                "headline": f"{MONTHS[first - 1]} {month_year}",
                "lines": [
                    f"{digits[0]} and {digits[2]} (1st & 3rd digits): month, {MONTHS[first - 1]}.",
                    f"{digits[1]} and {digits[3]} (2nd & 4th digits): year, {month_year}.",
                    _lv_factory_line(before),
                ],
            }],
            "notes": list(_LV_NOTES),
            "disclaimer": DISCLAIMER,
        }
    week_year = _full_year(yy, 2007, 2021)
    if week_year is None:
        return {
            "brand": "louis-vuitton",
            "status": "unmatched",
            "message": f"No guide records a printed date code for 20{yy:02d}. Louis Vuitton transitioned to microchips around March 2021.",
            "notes": [_LV_NOTES[1]],
            "disclaimer": DISCLAIMER,
        }
    if not (1 <= first <= 54):
        return {
            "brand": "louis-vuitton",
            "status": "unmatched",
            "message": f"{digits[0]} and {digits[2]} make {first}, which is not a valid week (1-54) for 2007-2021.",
            "notes": [_LV_NOTES[1]],
            "disclaimer": DISCLAIMER,
        }
    lines = [
        f"{digits[0]} and {digits[2]} (1st & 3rd digits): week {first}, around {_month_of_week(first, week_year)} {week_year}.",
        f"{digits[1]} and {digits[3]} (2nd & 4th digits): year, {week_year}.",
    ]
    if first >= 53:
        lines.append(f"Week {first} is unusual: only some years have a week 53.")
    lines.append(_lv_factory_line(before))
    return {
        "brand": "louis-vuitton",
        "status": "read",
        "readings": [{"label": "2007 to 2021 code", "headline": f"Week {first} of {week_year}", "lines": lines}],
        "notes": list(_LV_NOTES),
        "disclaimer": DISCLAIMER,
    }


# --- Chanel ---
CHANEL_SERIES: Dict[int, Dict[str, Any]] = {
    0: {"us": (1986, 1988), "komehyo": (1985, 1993), "grare": (1985, 1985)},
    1: {"us": (1989, 1991), "komehyo": (1985, 1993), "grare": (1990, 1990)},
    2: {"us": (1991, 1994), "komehyo": (1985, 1999), "grare": (1992, 1992)},
    3: {"us": (1994, 1996), "komehyo": (1994, 1999), "grare": (1995, 1995)},
    4: {"us": (1996, 1997), "komehyo": (1994, 1999), "grare": (1997, 1997)},
    5: {"us": (1997, 1999), "komehyo": (1994, 2000), "grare": (1998, 1998)},
    6: {"us": (2000, 2002), "komehyo": (2000, 2001), "grare": (2000, 2000)},
    7: {"us": (2002, 2003), "komehyo": (2001, 2002), "grare": (2001, 2001)},
    8: {"us": (2003, 2004), "komehyo": (2003, 2004), "grare": (2003, 2003)},
    9: {"us": (2004, 2005), "komehyo": (2004, 2005), "grare": (2004, 2004)},
    10: {"us": (2005, 2006), "komehyo": (2005, 2006), "grare": (2005, 2006)},
    11: {"us": (2006, 2008), "komehyo": (2007, 2008), "grare": (2007, 2007)},
    12: {"us": (2008, 2009), "komehyo": (2008, 2009), "grare": (2008, 2008)},
    13: {"us": (2009, 2010), "komehyo": (2009, 2010), "grare": (2009, 2009)},
    14: {"us": (2010, 2011), "komehyo": (2010, 2011), "grare": (2010, 2010)},
    15: {"us": (2011, 2012), "komehyo": (2011, 2012), "grare": (2011, 2011)},
    16: {"us": (2012, 2012), "komehyo": (2012, 2013), "grare": (2012, 2012)},
    17: {"us": (2012, 2013), "komehyo": (2013, 2013), "grare": (2013, 2013)},
    18: {"us": (2013, 2014), "komehyo": (2013, 2014), "grare": (2014, 2014)},
    19: {"us": (2014, 2014), "komehyo": (2014, 2014), "grare": (2014, 2014)},
    20: {"us": (2014, 2015), "komehyo": (2014, 2015), "grare": (2014, 2014)},
    21: {"us": (2014, 2016), "komehyo": (2015, 2015), "grare": (2015, 2015)},
    22: {"us": (2016, 2017), "komehyo": (2016, 2016), "grare": (2016, 2016)},
    23: {"us": (2016, 2017), "komehyo": (2016, 2017), "grare": (2016, 2016)},
    24: {"us": (2017, 2018), "komehyo": (2017, 2018), "grare": (2017, 2017)},
    25: {"us": (2017, 2018), "komehyo": (2018, 2018), "grare": (2017, 2017)},
    26: {"us": (2018, 2019), "komehyo": (2018, 2018), "grare": (2018, 2018)},
    27: {"us": (2018, 2019), "komehyo": (2019, 2019), "grare": (2019, 2019)},
    28: {"us": (2019, 2020), "komehyo": (2019, 2019), "grare": (2019, 2019)},
    29: {"us": (2019, 2020), "komehyo": (2019, 2020), "grare": (2019, 2019)},
    30: {"us": (2019, 2020), "komehyo": (2020, 2021), "grare": (2020, 2020)},
    31: {"us": (2021, 2022), "grare": (2021, 2021)},
    32: {"us": (2022, 2022), "note": "Madison Avenue Couture reported 31 and 32 series numbers on bags in 2021."},
}


def _fmt_span(span: Tuple[int, int]) -> str:
    return str(span[0]) if span[0] == span[1] else f"{span[0]} to {span[1]}"


def decode_chanel(text: str) -> Dict[str, Any]:
    code = _compact(text)
    if not code:
        return {"brand": "chanel", "status": "empty", "message": "Enter the sticker or card serial such as 21045678.", "disclaimer": DISCLAIMER}
    plate_note = "Since spring 2021 Chanel bags use a metal microchip plate with alphanumeric codes that do not encode a date."
    if re.match(r"^[A-Z0-9]{8}$", code) and re.search(r"[A-Z]", code):
        return {"brand": "chanel", "status": "unmatched", "message": f"{code} looks like a post-2021 metal plate code.", "notes": [plate_note], "disclaimer": DISCLAIMER}
    if not code.isdigit():
        return {"brand": "chanel", "status": "unmatched", "message": "Chanel sticker numbers are all digits: 7 digits up to 2005, 8 digits after.", "notes": [plate_note], "disclaimer": DISCLAIMER}
    base_notes = [
        "A series ran 1 to 3 years; Chanel publishes no official serial-to-year chart.",
        "The interior sticker and authenticity card should share the same number.",
    ]
    if len(code) == 6:
        return {
            "brand": "chanel",
            "status": "read",
            "readings": [{"label": "6-digit sticker", "headline": "Mid-1980s", "lines": ["Earliest stickers before the 7-digit 0 series."]}],
            "notes": base_notes,
            "disclaimer": DISCLAIMER,
        }
    series = int(code[0]) if len(code) == 7 else (int(code[:2]) if len(code) == 8 else None)
    row = CHANEL_SERIES.get(series) if series is not None else None
    length_fits = series is not None and ((len(code) == 8) == (series >= 10))
    if not row or not length_fits:
        return {
            "brand": "chanel",
            "status": "unmatched",
            "message": f"No chart lists a Chanel series matching {code}.",
            "notes": ["7-digit stickers run 0-9 (up to 2005); 8-digit stickers run 10-32 (2005-2022)."],
            "disclaimer": DISCLAIMER,
        }
    lines = [f"US resellers' charts: {_fmt_span(row['us'])}"]
    if "komehyo" in row:
        lines.append(f"Komehyo (Japan): {_fmt_span(row['komehyo'])}")
    if "grare" in row:
        lines.append(f"Gallery Rare (Japan): {_fmt_span(row['grare'])}")
    if "note" in row:
        lines.append(row["note"])
    firsts = [row[k][0] for k in ("us", "komehyo", "grare") if k in row]
    spread = max(firsts) - min(firsts)
    notes = ([f"Charts start this series up to {spread} years apart."] if spread >= 2 else []) + base_notes
    return {
        "brand": "chanel",
        "status": "read",
        "readings": [{"label": f"{series} series, {len(code)} digits", "headline": _fmt_span(row["us"]), "lines": lines}],
        "notes": notes,
        "disclaimer": DISCLAIMER,
    }


# --- Hermes ---
_ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
HERMES_SERIES = {
    "plain": (1945, _ALPHA),
    "circle": (1971, _ALPHA),
    "square": (1997, _ALPHA[:18]),  # A..R
}
HERMES_SINCE_2015: Dict[str, int] = {
    "T": 2015, "X": 2016, "A": 2017, "C": 2018, "D": 2019, "Y": 2020,
    "Z": 2021, "U": 2022, "B": 2023, "W": 2024, "K": 2025, "G": 2026,
}
HERMES_DISAGREEMENTS = {
    "C": "Labellov gives C for 2019; other major charts give 2018.",
    "D": "Labellov gives C rather than D for 2019; other major charts give D.",
    "T": "Baghunter (2016) put T in a square for 2016; other charts give plain T for 2015.",
}


def decode_hermes(text: str, shape: str = "none") -> Dict[str, Any]:
    sh = shape.strip().lower()
    if sh not in ("none", "circle", "square"):
        raise ValueError("Hermes shape must be 'none', 'circle', or 'square'.")
    m = re.search(r"[A-Z]", text.strip().upper())
    if not m:
        return {"brand": "hermes", "status": "empty", "message": "Enter the date-stamp letter such as K or X.", "disclaimer": DISCLAIMER}
    letter = m.group(0)
    agree = "All major compared charts agree on this year."
    notes = [
        "The blind stamp marks production year, not retail sale year.",
        "Adjacent artisan/workshop marks are internal to Hermes.",
    ]
    if sh == "none":
        readings: List[Dict[str, Any]] = []
        idx = HERMES_SERIES["plain"][1].find(letter)
        if idx >= 0:
            readings.append({
                "label": "Plain letter, 1945 to 1970",
                "headline": str(1945 + idx),
                "lines": ["First series ran A (1945) to Z (1970) with no shape.", agree],
            })
        if letter == "R":
            readings.append({
                "label": "R without square, late 2014",
                "headline": "2014",
                "lines": ["Some late-2014 pieces carry a plain R as the square was phased out."],
            })
        if letter in HERMES_SINCE_2015:
            yr = HERMES_SINCE_2015[letter]
            lines = ["Since 2015 letters have no shape and skip around the alphabet."]
            lines.append(
                "Reported for 2026 by collectors and press; not yet added to every reseller chart."
                if yr == 2026 else agree
            )
            if letter in HERMES_DISAGREEMENTS:
                lines.append(HERMES_DISAGREEMENTS[letter])
            readings.append({"label": "Plain letter, since 2015", "headline": str(yr), "lines": lines})
        if letter == "S":
            notes.insert(0, "A lone S beside the logo usually marks a staff-discount sale, not a production year.")
        if len(readings) > 1:
            notes.insert(0, "Plain letters repeat across decades; model history (e.g., Birkin introduced 1984) separates eras.")
        else:
            notes.insert(0, f"No chart assigns {letter} to a year since 2015 yet.")
        return {"brand": "hermes", "status": "read", "readings": readings, "notes": notes, "disclaimer": DISCLAIMER}

    first, letters = HERMES_SERIES[sh]
    idx = letters.find(letter)
    if idx < 0:
        return {
            "brand": "hermes",
            "status": "unmatched",
            "message": f"No chart lists {letter} in a square (square series ran A=1997 through R=2014).",
            "notes": ["An empty square next to the logo marks alligator leather, not a year."],
            "disclaimer": DISCLAIMER,
        }
    label = "Letter in a circle, 1971 to 1996" if sh == "circle" else "Letter in a square, 1997 to 2014"
    return {
        "brand": "hermes",
        "status": "read",
        "readings": [{"label": label, "headline": str(first + idx), "lines": [agree]}],
        "notes": notes,
        "disclaimer": DISCLAIMER,
    }


# --- Gucci ---
GUCCI_STYLES: Dict[str, str] = {
    "443497": "GG Marmont small shoulder bag",
    "447632": "GG Marmont small shoulder bag (small camera bag)",
    "448065": "GG Marmont mini shoulder bag",
    "602204": "Gucci Horsebit 1955 shoulder bag",
    "645061": "Jackie 1961 large bag",
}
_GUCCI_STYLE_RE = re.compile(r"^(\d{5,7}|[A-Z](?=[A-Z0-9]*\d)[A-Z0-9]{5})$")
_GUCCI_SUPPLIER_RE = re.compile(r"^\d{4,6}$")


def decode_gucci(text: str) -> Dict[str, Any]:
    groups = [g for g in re.split(r"[\s.·•\-–/]+", text.upper().strip()) if g]
    if not groups:
        return {"brand": "gucci", "status": "empty", "message": "Enter both numbers from the leather tag.", "disclaimer": DISCLAIMER}
    notes = [
        "Black fabric square-code tags (since ~2014-2017) have no verified multi-source year decoder.",
        "Selected items since Dec 2021 carry a Gucci Authenticity Tag NFC chip.",
    ]

    def _style_reading(style: str, supplier: Optional[str] = None, extra: Optional[str] = None) -> Dict[str, Any]:
        model = GUCCI_STYLES.get(style)
        lines = [
            f"{style} is the model style number (shared by every bag of that model).",
            f"On gucci.com, style {style} corresponds to the {model}." if model else f"Search 'Style {style}' on gucci.com to identify the model.",
        ]
        if style[0].isalpha():
            lines.append("Since 2026 some new Gucci style numbers start with a letter.")
        if supplier:
            lines.append(f"{supplier} is what resellers call the supplier/batch code; Gucci does not publish a decoder for it.")
        if extra:
            lines.append(extra)
        lines.append("Neither number encodes the production year.")
        return {"label": "Leather tag, two numbers" if supplier else "Style number", "headline": f"Style {style}", "lines": lines}

    if len(groups) >= 3 and all(g.isdigit() for g in groups):
        return {
            "brand": "gucci",
            "status": "read",
            "readings": [{
                "label": "Three groups of numbers",
                "headline": "Vintage tag",
                "lines": ["Late-1970s to 1990s Gucci tags carry three numeric groups; no verified chart maps them to a year."],
            }],
            "notes": notes,
            "disclaimer": DISCLAIMER,
        }
    if len(groups) == 2 and _GUCCI_STYLE_RE.match(groups[0]) and _GUCCI_SUPPLIER_RE.match(groups[1]):
        return {"brand": "gucci", "status": "read", "readings": [_style_reading(groups[0], groups[1])], "notes": notes, "disclaimer": DISCLAIMER}
    if len(groups) == 1 and re.match(r"^\d{10,13}$", groups[0]):
        extra = "Assumed first 6 digits are the style number; verify the row break on your tag."
        return {"brand": "gucci", "status": "read", "readings": [_style_reading(groups[0][:6], groups[0][6:], extra)], "notes": notes, "disclaimer": DISCLAIMER}
    if len(groups) == 1 and _GUCCI_STYLE_RE.match(groups[0]):
        return {"brand": "gucci", "status": "read", "readings": [_style_reading(groups[0])], "notes": notes, "disclaimer": DISCLAIMER}
    return {
        "brand": "gucci",
        "status": "unmatched",
        "message": "Does not match Gucci leather-tag style/supplier number formats.",
        "notes": ["Most tags have a 5-7 digit style row above a 4-6 digit supplier code."],
        "disclaimer": DISCLAIMER,
    }


# --- Coach ---
COACH_MONTH_LETTERS = "ABCDEFGHJKLM"
_COACH_SOURCE = "Collector/reseller consensus reference; Coach does not publish creed decoding rules or authenticate serials."


def decode_coach(text: str, current_year: Optional[int] = None) -> Dict[str, Any]:
    yr_now = current_year if current_year is not None else _dt.date.today().year
    code = text.upper().strip()
    code = re.sub(r"^NO(\.\s*|\s+|(?=\d))", "", code)
    code = re.sub(r"\s*[-–]\s*", "-", code)
    code = re.sub(r"\s+", "", code)
    if not code:
        return {"brand": "coach", "status": "empty", "message": "Enter the creed or tag number such as F5D-9966.", "disclaimer": DISCLAIMER}
    if re.match(r"^(\d{3}-\d{4}|\d{4}-\d{3}|\d{7,8})$", code):
        return {
            "brand": "coach",
            "status": "read",
            "readings": [{
                "label": "All-digit number",
                "headline": "Before 1994",
                "lines": ["All-digit registration numbers (late 1970s-1993) give no encoded date, plant, or style."],
            }],
            "notes": [_COACH_SOURCE],
            "disclaimer": DISCLAIMER,
        }
    parts = code.split("-")
    if len(parts) != 2 or not re.match(r"^[A-Z0-9]{3,7}$", parts[1]) or not re.search(r"\d", parts[1]):
        return {
            "brand": "coach",
            "status": "unmatched",
            "message": "Include the dash as stamped on the bag, such as F5D-9966 or J1373-F15034.",
            "notes": ["Small leather goods and pre-mid-1970s bags often have no creed number."],
            "disclaimer": DISCLAIMER,
        }
    prefix, style = parts
    if re.match(r"^[A-Z]{2}$", prefix):
        return {
            "brand": "coach",
            "status": "unmatched",
            "message": "Two letters before the dash are not a production date code.",
            "notes": ["Some post-2017 creeds carry a placeholder two-letter code while the real style is on an interior fabric tag."],
            "disclaimer": DISCLAIMER,
        }
    m1 = re.match(r"^([A-Z])(\d)([A-Z0-9])$", prefix)
    m2 = re.match(r"^([A-Z])(\d{2})(\d{2}|[A-Z0-9])$", prefix)
    if m1:
        digit = int(m1.group(2))
        year = 1990 + digit if digit >= 4 else 2000 + digit
        label, m_letter, y_code, plant = "Creed code, 1994 to 2003", m1.group(1), m1.group(2), m1.group(3)
    elif m2:
        year = 2000 + int(m2.group(2))
        if year < 2004 or year > yr_now:
            return {"brand": "coach", "status": "unmatched", "message": f"Year {year} in prefix {prefix} is outside the 2004-{yr_now} two-digit range.", "notes": [_COACH_SOURCE], "disclaimer": DISCLAIMER}
        label = "Creed code, 2004 to 2006" if len(m2.group(3)) == 1 else "Code from late 2006 on"
        m_letter, y_code, plant = m2.group(1), m2.group(2), m2.group(3)
    else:
        return {"brand": "coach", "status": "unmatched", "message": f"{prefix} does not fit recorded Coach prefix formats.", "notes": [_COACH_SOURCE], "disclaimer": DISCLAIMER}

    mi = COACH_MONTH_LETTERS.find(m_letter)
    month = MONTHS[mi] if mi >= 0 else None
    outlet = bool(re.match(r"^F\d", style))
    pilot = bool(re.search(r"\dP$", style))
    core = style[1 if outlet else 0 : (-1 if pilot else len(style))]
    lines = [
        f"{m_letter}: {month} (A=Jan through M=Dec, skipping I)." if month else f"{m_letter}: outside standard A-M (skip I) month letters.",
        f"{y_code}: {year}.",
        f"{plant}: plant code (Coach has never published a plant-code table).",
        f"{core}: style number.",
    ]
    if outlet:
        lines.append("Leading F indicates made for Coach Factory Outlet.")
    if pilot:
        lines.append("Trailing P indicates a pilot/trial run bag.")
    notes = (["From 2014 most bags moved this code from the leather creed to an interior fabric tag."] if year >= 2014 else []) + [_COACH_SOURCE]
    return {
        "brand": "coach",
        "status": "read",
        "readings": [{"label": label, "headline": f"{month} {year}" if month else str(year), "lines": lines}],
        "notes": notes,
        "disclaimer": DISCLAIMER,
    }


def decode_bag_code(brand: str, code: str, shape: str = "none", current_year: Optional[int] = None) -> Dict[str, Any]:
    """Dispatch to one of the 5 supported luxury bag code decoders."""
    b = brand.strip().lower().replace("_", "-").replace(" ", "-")
    if b in ("louis-vuitton", "lv"):
        return decode_louis_vuitton(code)
    if b == "chanel":
        return decode_chanel(code)
    if b in ("hermes", "hermès"):
        return decode_hermes(code, shape=shape)
    if b == "gucci":
        return decode_gucci(code)
    if b == "coach":
        return decode_coach(code, current_year=current_year)
    raise ValueError(f"Unsupported bag brand '{brand}'. Supported: louis-vuitton, chanel, hermes, gucci, coach.")
