"""FTC 16 CFR Part 23 US jewelry stamp parser & decoder."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .coins import DISCLAIMER, PURITY_MULTIPLIERS, spot_per_gram_from_troy_oz

MIN_KARAT = 8
KARAT_PURITY: Dict[int, float] = {
    9: PURITY_MULTIPLIERS["9k"],
    10: PURITY_MULTIPLIERS["10k"],
    14: PURITY_MULTIPLIERS["14k"],
    18: PURITY_MULTIPLIERS["18k"],
    22: PURITY_MULTIPLIERS["22k"],
    24: PURITY_MULTIPLIERS["24k"],
}

FINENESS_METALS: Dict[int, Tuple[str, ...]] = {
    333: ("gold",),
    375: ("gold",),
    416: ("gold",),
    417: ("gold",),
    500: ("gold",),
    583: ("gold",),
    585: ("gold",),
    625: ("gold",),
    750: ("gold",),
    800: ("silver",),
    830: ("silver",),
    833: ("gold",),
    835: ("silver",),
    850: ("platinum",),
    875: ("gold",),
    900: ("platinum", "silver"),
    916: ("gold",),
    917: ("gold",),
    925: ("silver",),
    950: ("platinum", "silver"),
    958: ("silver", "gold"),
    990: ("gold", "silver"),
    999: ("gold", "silver", "platinum"),
    9999: ("gold",),
}

COATING_WORDS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("vermeil", ("VERMEIL",)),
    ("heavy-gold-electroplate", ("HGE", "HGP", "HEAVY GOLD ELECTROPLATE", "HEAVY GOLD ELECTROPLATED", "HEAVY GOLD PLATE")),
    ("gold-electroplate", ("GEP", "GE", "GOLD ELECTROPLATE", "GOLD ELECTROPLATED")),
    ("gold-filled", ("GF", "GOLD FILLED")),
    ("rolled-gold-plate", ("RGP", "RG", "ROLLED GOLD", "GOLD OVERLAY")),
    ("gold-wash", ("GOLD WASH", "GOLD WASHED", "GOLD FLASH", "GOLD FLASHED")),
    ("gold-tone", ("GOLD TONE", "GOLDTONE")),
    ("silver-plate", ("EPNS", "EP", "SP", "SILVERPLATE", "SILVER PLATE", "SILVER PLATED", "QUADRUPLE PLATE", "TRIPLE PLATE")),
    ("gold-plate", ("GP", "GOLD PLATE", "GOLD PLATED", "PLATED")),
)

COATING_COPY: Dict[str, Dict[str, str]] = {
    "gold-plate": {
        "name": "Gold plated (GP)",
        "detail": (
            "A layer of gold over another metal. US rules (16 CFR 23.3) allow GP for a bonded layer of "
            "at least 1/40 of weight, or an electroplate at least 0.175 microns thick."
        ),
    },
    "gold-electroplate": {
        "name": "Gold electroplate (GE, GEP)",
        "detail": "Gold applied by electroplating, at least 0.175 microns thick and at least 10k under FTC rules. Too thin to weigh.",
    },
    "heavy-gold-electroplate": {
        "name": "Heavy gold electroplate (HGE)",
        "detail": "Electroplate at least 2.5 microns thick under FTC rules. Thicker than GE, still too thin to weigh.",
    },
    "gold-filled": {
        "name": "Gold filled (GF)",
        "detail": "A sheet of gold alloy bonded to a base-metal core. FTC 16 CFR 23.3(c)(2) requires at least 1/20 of total metal weight.",
    },
    "rolled-gold-plate": {
        "name": "Rolled gold plate (RGP)",
        "detail": "Bonded gold alloy layer thinner than gold filled: at least 1/40 of total metal weight under FTC rules.",
    },
    "vermeil": {
        "name": "Vermeil",
        "detail": "Sterling silver under a gold layer at least 2.5 microns thick and at least 10k (FTC 16 CFR 23.4). Shops price the sterling base.",
    },
    "gold-wash": {
        "name": "Gold wash or gold flash",
        "detail": "A very thin coat of gold with no FTC minimum thickness; below the minimum for gold plate.",
    },
    "gold-tone": {
        "name": "Gold tone",
        "detail": "Gold color only; does not indicate the piece contains gold.",
    },
    "silver-plate": {
        "name": "Silver plate (EPNS, EP, SP)",
        "detail": "A coat of silver over base metal. EPNS (electroplated nickel silver) contains no silver in the base alloy (15 U.S.C. 297).",
    },
}

MINIMUM_SHARE: Dict[str, float] = {
    "gold-filled": 1.0 / 20.0,
    "rolled-gold-plate": 1.0 / 40.0,
}

BASE_METALS: Tuple[Dict[str, Any], ...] = (
    {
        "words": ("NICKEL SILVER", "GERMAN SILVER", "ALPACA"),
        "name": "Nickel silver",
        "detail": "An alloy of copper, nickel and zinc, also sold as German silver or alpaca. Contains no silver.",
    },
    {
        "words": ("SS", "STAINLESS", "STEEL"),
        "name": "Stainless steel",
        "detail": "SS is not an FTC sterling mark (925, Sterling, Ster.) and is widely used for stainless steel. Test before treating as silver.",
    },
    {"words": ("TITANIUM",), "name": "Titanium", "detail": "Not a precious metal; no melt value."},
    {"words": ("TUNGSTEN",), "name": "Tungsten", "detail": "Not a precious metal; no melt value."},
    {"words": ("BRASS",), "name": "Brass", "detail": "Not a precious metal; no melt value."},
    {"words": ("COPPER",), "name": "Copper", "detail": "Not a precious metal; no melt value."},
)

PLATINUM_WORDS = ("PT", "PLAT", "PLATINUM")
IRIDIUM_WORDS = ("IRIDPLAT", "IRID", "IRIDIUM")
PALLADIUM_WORDS = ("PD", "PALL", "PALLADIUM")
STERLING_WORDS = ("STERLING", "STER")
SILVER_WORDS = ("S", "SILVER", "BRITANNIA")
COIN_SILVER_WORDS = ("COIN",)
STONE_WORDS = ("CZ",)
SILVER_NAMES = {900: "Coin silver", 958: "Britannia silver", 999: "Fine silver"}

_RE_KARAT_FIRST = re.compile(r"(?<![A-Z])K(\d{2})(?!\d)")
_RE_KARAT = re.compile(r"(?<![\d/])(\d{1,2})\s?(?:KARATS?|CARATS?|KT|CT|K)")
_RE_FRACTION = re.compile(r"(?<!\d)(\d{1,2})\s?/\s?(\d{1,3})(?!\d)")
_RE_IRIDIUM = re.compile(r"(\d{1,2})\s?%\s?IRID")
_RE_NUMBER = re.compile(r"(?<![\d/])\d{3,4}(?![\d/])")


def karat_purity(karat: int) -> float:
    return KARAT_PURITY.get(karat, round((karat / 24.0) * 1000.0) / 1000.0)


def parse_stamp(text: str) -> Dict[str, Any]:
    if not isinstance(text, str) or len(text) > 128:
        raise ValueError("Stamp text must be a string up to 128 characters.")
    s = text.upper()
    s = re.sub(r"[.,'’]", "", s)
    s = re.sub(r"[-_+&]", " ", s)
    s = _RE_KARAT_FIRST.sub(r" \1K ", s)

    karats: List[int] = []

    def _collect_karat(match: re.Match[str]) -> str:
        karats.append(int(match.group(1)))
        return " "

    s = _RE_KARAT.sub(_collect_karat, s)

    fraction: Optional[float] = None
    fmatch = _RE_FRACTION.search(s)
    if fmatch:
        denom = int(fmatch.group(2))
        if denom > 0:
            val = int(fmatch.group(1)) / denom
            if 0.0 < val < 1.0:
                fraction = val
        s = _RE_FRACTION.sub(" ", s, count=1)

    iridium_percent: Optional[int] = None
    imatch = _RE_IRIDIUM.search(s)
    if imatch:
        iridium_percent = int(imatch.group(1))
        s = _RE_IRIDIUM.sub(" IRID", s, count=1)

    numbers = [int(n) for n in _RE_NUMBER.findall(s)]
    letters = re.sub(r"[^A-Z]+", " ", s).strip()
    return {
        "karats": karats,
        "numbers": numbers,
        "fraction": fraction,
        "iridium_percent": iridium_percent,
        "words": f" {letters} ",
    }


def _has_word(parts: Dict[str, Any], words: Sequence[str]) -> bool:
    hay = parts["words"]
    return any(f" {w} " in hay for w in words)


def _solid_reading(metal: str, purity: float) -> Dict[str, Any]:
    fineness = round(purity * 1000)
    karat = round(purity * 24)
    pct = f"{purity * 100:.2f}".rstrip("0").rstrip(".") + "%"
    if metal == "gold":
        name = f"{karat}k gold"
        detail = f"{pct} gold, {karat} karat"
    elif metal == "platinum":
        name = f"Platinum {fineness}"
        detail = f"{pct} platinum"
    else:
        if purity == PURITY_MULTIPLIERS["sterling_silver"]:
            name = "Sterling silver"
        else:
            name = SILVER_NAMES.get(fineness, f"{fineness} silver")
        detail = f"{pct} silver"
    return {
        "kind": "solid",
        "metal": metal,
        "purity": purity,
        "fineness": fineness,
        "name": name,
        "detail": detail,
    }


def _solid_readings(parts: Dict[str, Any], notes: List[str]) -> List[Dict[str, Any]]:
    platinum = _has_word(parts, (*PLATINUM_WORDS, *IRIDIUM_WORDS))
    silver = _has_word(parts, (*SILVER_WORDS, *STERLING_WORDS, *COIN_SILVER_WORDS))
    named: Optional[str] = (
        "platinum" if platinum else "silver" if silver else "gold" if _has_word(parts, ("GOLD", "AU")) else None
    )
    readings: List[Dict[str, Any]] = [
        _solid_reading("gold", karat_purity(k)) for k in parts["karats"] if MIN_KARAT <= k <= 24
    ]
    for num in parts["numbers"]:
        metals = FINENESS_METALS.get(num)
        if not metals:
            continue
        matching = tuple(m for m in metals if m == named) if named else metals
        if len(matching) > 1:
            notes.append(
                f"{num} is used on more than one metal; inspect the metal color and companion marks to distinguish them."
            )
        purity = 0.9999 if num == 9999 else num / 1000.0
        for m in matching:
            readings.append(_solid_reading(m, purity))

    if not any(r["metal"] == "platinum" for r in readings) and platinum:
        irid = parts["iridium_percent"]
        if irid is not None and 0 < irid < 100:
            readings.append(_solid_reading("platinum", (100 - irid) / 100.0))
        elif _has_word(parts, IRIDIUM_WORDS):
            notes.append("IRIDPLAT marks platinum alloyed with iridium; typically 90% platinum / 10% iridium.")
            readings.append(_solid_reading("platinum", PURITY_MULTIPLIERS["platinum_900"]))
        else:
            readings.append(_solid_reading("platinum", PURITY_MULTIPLIERS["platinum_950"]))

    if not any(r["metal"] == "silver" for r in readings):
        if _has_word(parts, STERLING_WORDS):
            readings.append(_solid_reading("silver", PURITY_MULTIPLIERS["sterling_silver"]))
        elif _has_word(parts, COIN_SILVER_WORDS):
            readings.append(_solid_reading("silver", PURITY_MULTIPLIERS["silver_900"]))

    deduped: List[Dict[str, Any]] = []
    seen = set()
    for r in readings:
        key = (r["metal"], r["purity"])
        if key not in seen:
            seen.add(key)
            deduped.append(r)
    return deduped


def decode_stamp(text: str) -> Dict[str, Any]:
    """Decode an FTC US or international jewelry hallmark/fineness stamp."""
    parts = parse_stamp(text)
    notes: List[str] = []
    readings: List[Dict[str, Any]] = []

    coating: Optional[str] = None
    for cid, words in COATING_WORDS:
        if _has_word(parts, words):
            coating = cid
            break

    base = next((b for b in BASE_METALS if _has_word(parts, b["words"])), None)

    if _has_word(parts, PALLADIUM_WORDS):
        fineness = next((n for n in parts["numbers"] if 500 <= n <= 999), None)
        readings.append(
            {
                "kind": "other",
                "name": f"Palladium {fineness}" if fineness else "Palladium",
                "detail": "Palladium is a platinum-group metal; confirm local dealer refining rates.",
            }
        )
    elif coating:
        solid = _solid_readings(parts, [])
        gold = next((r for r in solid if r["metal"] == "gold"), None)
        gold_karat = parts["karats"][0] if parts["karats"] else (round(gold["purity"] * 24) if gold else None)
        minimum = MINIMUM_SHARE.get(coating)
        share = (parts["fraction"] if parts["fraction"] is not None else minimum) if minimum is not None else None
        readings.append(
            {
                "kind": "coated",
                "coating": coating,
                "name": COATING_COPY[coating]["name"],
                "detail": COATING_COPY[coating]["detail"],
                "karat": None if coating == "silver-plate" else gold_karat,
                "share": share,
                "share_is_minimum": bool(share is not None and parts["fraction"] is None),
            }
        )
        silver_base = coating == "vermeil" or any(r["metal"] == "silver" for r in solid)
        if silver_base and coating != "silver-plate":
            readings.append(_solid_reading("silver", PURITY_MULTIPLIERS["sterling_silver"]))
            notes.append("The gold is a coat over sterling silver, so the sterling silver base is what a shop prices.")
        elif base:
            notes.append(f"The metal under the coat is {base['name'].lower()}, which has no melt value.")
    else:
        readings.extend(_solid_readings(parts, notes))

    if not readings and base:
        readings.append({"kind": "other", "name": base["name"], "detail": base["detail"]})
    elif not readings and _has_word(parts, ("SILVER",)):
        readings.append(
            {
                "kind": "other",
                "name": "Silver, purity not stated",
                "detail": "FTC rules require silver marks to state fineness (e.g. 925, 800); a shop must test an unmarked silver stamp.",
            }
        )

    if _has_word(parts, STONE_WORDS):
        notes.append("CZ marks a cubic zirconia stone, not a diamond.")

    unique_notes = list(dict.fromkeys(notes))
    return {
        "input": text,
        "status": "decoded" if readings else "unrecognized",
        "readings": readings,
        "notes": unique_notes,
        "disclaimer": DISCLAIMER,
    }


def filled_gold_quote(
    grams: float,
    share: float,
    karat: int,
    spot_usd_per_troy_oz: float,
) -> Dict[str, Any]:
    """Estimate pure gold content and melt value inside a gold-filled / RGP piece using caller-supplied spot."""
    if grams <= 0 or share <= 0 or share >= 1 or karat < MIN_KARAT or karat > 24:
        raise ValueError("Invalid grams, share, or karat for filled gold quote.")
    spot_g = spot_per_gram_from_troy_oz(spot_usd_per_troy_oz)
    layer_grams = grams * share
    pure_grams = layer_grams * karat_purity(karat)
    return {
        "grams": round(grams, 4),
        "share": share,
        "karat": karat,
        "layer_grams": round(layer_grams, 4),
        "pure_grams": round(pure_grams, 4),
        "melt_usd": round(pure_grams * spot_g, 2),
        "spot_usd_per_troy_oz": round(float(spot_usd_per_troy_oz), 4),
        "disclaimer": DISCLAIMER,
    }
