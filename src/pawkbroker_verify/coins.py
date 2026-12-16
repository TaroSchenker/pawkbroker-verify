"""NIST Handbook 44 weights, US statutory silver coins, and caller-spot melt & pawn LTV math.

Zero external API or spot-price calls: every valuation function requires a caller-supplied
``spot_usd_per_troy_oz`` argument.
"""

from __future__ import annotations

import math
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, List, Mapping, Sequence


def _r2(val: float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

DISCLAIMER = (
    "Educational reference only. Output is derived from published statutory specifications "
    "and collector/reseller reference charts. Not an official authentication, formal appraisal, "
    "guaranteed offer, or legal/financial advice."
)

# Exact constants from NIST Handbook 44 Appendix C.
TROY_OZ_TO_GRAMS = 31.1034768
PENNYWEIGHT_TO_GRAMS = TROY_OZ_TO_GRAMS / 20.0
KITCHEN_OZ_TO_GRAMS = 28.349523125
POUND_TO_GRAMS = 453.59237
GRAIN_TO_GRAMS = 0.06479891

WEIGHT_UNIT_GRAMS: Dict[str, float] = {
    "gram": 1.0,
    "g": 1.0,
    "pennyweight": PENNYWEIGHT_TO_GRAMS,
    "dwt": PENNYWEIGHT_TO_GRAMS,
    "ounce": TROY_OZ_TO_GRAMS,
    "troy_oz": TROY_OZ_TO_GRAMS,
    "ozt": TROY_OZ_TO_GRAMS,
    "kitchen_ounce": KITCHEN_OZ_TO_GRAMS,
    "oz": KITCHEN_OZ_TO_GRAMS,
    "pound": POUND_TO_GRAMS,
    "lb": POUND_TO_GRAMS,
}

# FTC 16 CFR Part 23 standard purity multipliers.
PURITY_MULTIPLIERS: Dict[str, float] = {
    "24k": 0.999,
    "22k": 0.916,
    "18k": 0.75,
    "14k": 0.585,
    "10k": 0.417,
    "9k": 0.375,
    "platinum_999": 0.999,
    "platinum_950": 0.95,
    "platinum_900": 0.9,
    "platinum_850": 0.85,
    "silver_999": 0.999,
    "sterling_silver": 0.925,
    "silver_900": 0.9,
    "silver_800": 0.8,
}

# Scrap dealer payout band (70% to 85% of melt) and pawn LTV band (40% to 60% of resale).
SCRAP_DISCOUNT_LOW = 0.70
SCRAP_DISCOUNT_HIGH = 0.85
PAWN_LTV_LOW = 0.40
PAWN_LTV_HIGH = 0.60

MAX_WEIGHT = 100_000.0
MAX_SPOT_USD_PER_TROY_OZ = 500_000.0

_COINAGE_1873 = (
    "Coinage Act of 1873: 900 fine silver, half dollar 12.5 g, quarter and dime one half and one fifth of that"
)
_BLAND_ALLISON = "Bland-Allison Act of 1878: 412.5 grains of 900 fine silver"
_COINAGE_1965 = "Coinage Act of 1965 (Pub. L. 89-81): 11.5 g, containing 4.6 g of silver"
_MINT_1944 = "Annual Report of the Director of the Mint, 1944: 56% copper, 35% silver, 9% manganese, 77.16 grains"
_MINT_LISTING = "US Mint product listing: 99.9% silver, 0.859 troy oz of silver"

_DIME_SPEC = {"grams": 2.5, "fineness": 0.9, "silver_grams": 2.5 * 0.9, "source": _COINAGE_1873}
_QUARTER_SPEC = {"grams": 6.25, "fineness": 0.9, "silver_grams": 6.25 * 0.9, "source": _COINAGE_1873}
_HALF_SPEC = {"grams": 12.5, "fineness": 0.9, "silver_grams": 12.5 * 0.9, "source": _COINAGE_1873}
_HALF40_SPEC = {"grams": 11.5, "fineness": 0.4, "silver_grams": 4.6, "source": _COINAGE_1965}
_DOLLAR_SPEC = {
    "grams": 412.5 * GRAIN_TO_GRAMS,
    "fineness": 0.9,
    "silver_grams": 412.5 * GRAIN_TO_GRAMS * 0.9,
    "source": _BLAND_ALLISON,
}
_DOLLAR999_SPEC = {
    "grams": None,
    "fineness": 0.999,
    "silver_grams": 0.859 * TROY_OZ_TO_GRAMS,
    "source": _MINT_LISTING,
}
_WAR_NICKEL_SPEC = {"grams": 5.0, "fineness": 0.35, "silver_grams": 5.0 * 0.35, "source": _MINT_1944}
_FACE_DOLLAR_SPEC = {"grams": 25.0, "fineness": 0.9, "silver_grams": 25.0 * 0.9, "source": _COINAGE_1873}

SILVER_COINS: Dict[str, Dict[str, Any]] = {
    "roosevelt-dime": {
        "id": "roosevelt-dime",
        "label": "Roosevelt dime, 1946-1964",
        "by_face": False,
        **_DIME_SPEC,
    },
    "mercury-dime": {
        "id": "mercury-dime",
        "label": "Mercury dime, 1916-1945",
        "by_face": False,
        **_DIME_SPEC,
    },
    "barber-dime": {
        "id": "barber-dime",
        "label": "Barber dime, 1892-1916",
        "by_face": False,
        **_DIME_SPEC,
    },
    "washington-quarter": {
        "id": "washington-quarter",
        "label": "Washington quarter, 1932-1964",
        "by_face": False,
        **_QUARTER_SPEC,
    },
    "older-quarter": {
        "id": "older-quarter",
        "label": "Standing Liberty or Barber quarter, 1892-1930",
        "by_face": False,
        **_QUARTER_SPEC,
    },
    "kennedy-1964": {
        "id": "kennedy-1964",
        "label": "Kennedy half dollar, 1964",
        "by_face": False,
        **_HALF_SPEC,
    },
    "kennedy-40": {
        "id": "kennedy-40",
        "label": "Kennedy half dollar, 1965-1970 (40%)",
        "by_face": False,
        **_HALF40_SPEC,
    },
    "older-half": {
        "id": "older-half",
        "label": "Franklin, Walking Liberty or Barber half, 1892-1963",
        "by_face": False,
        **_HALF_SPEC,
    },
    "morgan-dollar": {
        "id": "morgan-dollar",
        "label": "Morgan dollar, 1878-1921",
        "by_face": False,
        **_DOLLAR_SPEC,
    },
    "peace-dollar": {
        "id": "peace-dollar",
        "label": "Peace dollar, 1921-1935",
        "by_face": False,
        **_DOLLAR_SPEC,
    },
    "modern-dollar": {
        "id": "modern-dollar",
        "label": "Morgan or Peace dollar, 2021 on (99.9%)",
        "by_face": False,
        **_DOLLAR999_SPEC,
    },
    "war-nickel": {
        "id": "war-nickel",
        "label": "War nickel, 1942-1945 (35%)",
        "by_face": False,
        **_WAR_NICKEL_SPEC,
    },
    "face-90": {
        "id": "face-90",
        "label": "Mixed 90% dimes, quarters and halves, by face value ($1 units)",
        "by_face": True,
        **_FACE_DOLLAR_SPEC,
    },
}


def _validate_positive_finite(name: str, value: float, upper: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number.")
    val = float(value)
    if not math.isfinite(val) or val <= 0 or val > upper:
        raise ValueError(f"{name} must be > 0 and <= {upper}.")
    return val


def to_grams(weight: float, unit: str = "gram") -> float:
    """Convert weight from gram, pennyweight, troy ounce, kitchen ounce, or pound to grams."""
    w = _validate_positive_finite("weight", weight, MAX_WEIGHT)
    key = unit.strip().lower()
    if key not in WEIGHT_UNIT_GRAMS:
        raise ValueError(f"Unsupported weight unit '{unit}'. Supported: {', '.join(sorted(WEIGHT_UNIT_GRAMS))}")
    return w * WEIGHT_UNIT_GRAMS[key]


def from_grams(grams: float, unit: str = "gram") -> float:
    """Convert grams to the requested weight unit."""
    g = _validate_positive_finite("grams", grams, MAX_WEIGHT * POUND_TO_GRAMS)
    key = unit.strip().lower()
    if key not in WEIGHT_UNIT_GRAMS:
        raise ValueError(f"Unsupported weight unit '{unit}'. Supported: {', '.join(sorted(WEIGHT_UNIT_GRAMS))}")
    return g / WEIGHT_UNIT_GRAMS[key]


def spot_per_gram_from_troy_oz(spot_usd_per_troy_oz: float) -> float:
    """Convert caller-supplied USD/troy oz spot price to USD/gram."""
    spot = _validate_positive_finite("spot_usd_per_troy_oz", spot_usd_per_troy_oz, MAX_SPOT_USD_PER_TROY_OZ)
    return spot / TROY_OZ_TO_GRAMS


def estimate_pawn_ltv(melt_usd: float) -> Dict[str, Any]:
    """Compute US scrap-dealer resale band (70-85%) and pawn-loan LTV band (40-60% of resale)."""
    if isinstance(melt_usd, bool) or not isinstance(melt_usd, (int, float)) or not math.isfinite(melt_usd) or melt_usd < 0:
        raise ValueError("melt_usd must be a non-negative finite number.")
    melt = float(melt_usd)
    resale_low = melt * SCRAP_DISCOUNT_LOW
    resale_high = melt * SCRAP_DISCOUNT_HIGH
    pawn_low = resale_low * PAWN_LTV_LOW
    pawn_high = resale_high * PAWN_LTV_HIGH
    return {
        "melt_usd": _r2(melt),
        "resale_low_usd": _r2(resale_low),
        "resale_high_usd": _r2(resale_high),
        "pawn_low_usd": _r2(pawn_low),
        "pawn_high_usd": _r2(pawn_high),
        "scrap_discount_band": [SCRAP_DISCOUNT_LOW, SCRAP_DISCOUNT_HIGH],
        "pawn_ltv_of_resale_band": [PAWN_LTV_LOW, PAWN_LTV_HIGH],
        "disclaimer": DISCLAIMER,
    }


def metal_melt_quote(
    weight: float,
    purity: str | float,
    spot_usd_per_troy_oz: float,
    unit: str = "gram",
) -> Dict[str, Any]:
    """Estimate precious-metal melt and pawn LTV ranges from caller-supplied spot USD/troy oz."""
    grams = to_grams(weight, unit)
    spot_g = spot_per_gram_from_troy_oz(spot_usd_per_troy_oz)
    if isinstance(purity, str):
        pkey = purity.strip().lower()
        if pkey not in PURITY_MULTIPLIERS:
            raise ValueError(f"Unsupported purity '{purity}'. Supported: {', '.join(PURITY_MULTIPLIERS)}")
        mult = PURITY_MULTIPLIERS[pkey]
        purity_label = pkey
    else:
        mult = _validate_positive_finite("purity", purity, 1.0)
        purity_label = f"{mult:.3f}"
    pure_grams = grams * mult
    melt = pure_grams * spot_g
    ltv = estimate_pawn_ltv(melt)
    return {
        "weight_grams": round(grams, 4),
        "purity": purity_label,
        "fineness_multiplier": mult,
        "pure_grams": round(pure_grams, 4),
        "pure_troy_oz": round(pure_grams / TROY_OZ_TO_GRAMS, 6),
        "spot_usd_per_troy_oz": round(float(spot_usd_per_troy_oz), 4),
        "spot_usd_per_gram": round(spot_g, 6),
        **ltv,
    }


def list_silver_coins() -> List[Dict[str, Any]]:
    """Return all supported US statutory silver coin definitions."""
    return [dict(v) for v in SILVER_COINS.values()]


def coin_melt_quote(
    coin_id: str,
    spot_usd_per_troy_oz: float,
    count: float = 1,
) -> Dict[str, Any]:
    """Calculate US statutory silver coin melt and pawn LTV from caller-supplied silver spot."""
    key = coin_id.strip().lower()
    if key not in SILVER_COINS:
        raise ValueError(f"Unknown coin_id '{coin_id}'. Supported: {', '.join(SILVER_COINS)}")
    qty = _validate_positive_finite("count", count, MAX_WEIGHT)
    spot_g = spot_per_gram_from_troy_oz(spot_usd_per_troy_oz)
    coin = SILVER_COINS[key]
    silver_grams = coin["silver_grams"] * qty
    melt = silver_grams * spot_g
    ltv = estimate_pawn_ltv(melt)
    return {
        "coin_id": key,
        "label": coin["label"],
        "count": qty,
        "fineness": coin["fineness"],
        "silver_grams": round(silver_grams, 4),
        "silver_troy_oz": round(silver_grams / TROY_OZ_TO_GRAMS, 6),
        "spot_usd_per_troy_oz": round(float(spot_usd_per_troy_oz), 4),
        "source": coin["source"],
        **ltv,
    }


def coins_melt_quote(
    lines: Sequence[Mapping[str, Any]],
    spot_usd_per_troy_oz: float,
) -> Dict[str, Any]:
    """Price multiple US silver coin lines together with one combined payout band."""
    if not lines or len(lines) > 50:
        raise ValueError("lines must contain between 1 and 50 coin entries.")
    spot_g = spot_per_gram_from_troy_oz(spot_usd_per_troy_oz)
    priced: List[Dict[str, Any]] = []
    total_silver_grams = 0.0
    for item in lines:
        cid = str(item["coin_id"]).strip().lower()
        if cid not in SILVER_COINS:
            raise ValueError(f"Unknown coin_id '{cid}'.")
        qty = _validate_positive_finite("count", item.get("count", 1), MAX_WEIGHT)
        sg = SILVER_COINS[cid]["silver_grams"] * qty
        total_silver_grams += sg
        priced.append(
            {
                "coin_id": cid,
                "label": SILVER_COINS[cid]["label"],
                "count": qty,
                "silver_grams": round(sg, 4),
                "melt_usd": round(sg * spot_g, 2),
            }
        )
    melt = total_silver_grams * spot_g
    return {
        "spot_usd_per_troy_oz": round(float(spot_usd_per_troy_oz), 4),
        "total_silver_grams": round(total_silver_grams, 4),
        "total_silver_troy_oz": round(total_silver_grams / TROY_OZ_TO_GRAMS, 6),
        "lines": priced,
        **estimate_pawn_ltv(melt),
    }
