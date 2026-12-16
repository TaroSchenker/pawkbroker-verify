# pawkbroker-verify

Zero-dependency offline Python library and CLI from [PawkBroker](https://pawkbroker.com/) for:

- **FTC US Jewelry Stamp Decoding** (`16 CFR Part 23` karat, fineness, gold-filled `GF`, rolled gold plate `RGP`, vermeil, electroplate `GE`/`HGE`, sterling, coin silver, platinum, iridium-platinum, palladium, and base-metal warnings) — see the [Jewelry Stamp Decoder](https://pawkbroker.com/tools/jewelry-stamp-decoder)
- **Luxury Bag Date-Code & Serial Format References** across five houses (**Louis Vuitton**, **Chanel**, **Hermès**, **Gucci**, and **Coach**) — see the [Designer Bag Serial Number Lookup](https://pawkbroker.com/tools/designer-bag-serial-number-lookup)
- **Vintage Watch Serial References** across three makers (**Rolex**, **Omega**, and **Seiko**) — see the [Watch Serial Number Lookup](https://pawkbroker.com/tools/watch-serial-number-lookup)
- **US Statutory Silver Coin Melt & Caller-Spot Pawn LTV Estimation** using NIST Handbook 44 exact conversions (`1 troy oz = 31.1034768 g`) and statutory US Coinage Act weights (90%, 40%, 35%, and 99.9% silver issues) — see the [Silver Coin Melt Value Reference](https://pawkbroker.com/silver-coin-melt-value)

## Zero External API Calls (Caller-Supplied Spot Only)

This package makes **zero network calls** and bundles **zero third-party live spot price feeds**. Every melt or pawn-LTV calculation requires an explicit caller-supplied `spot_usd_per_troy_oz` argument.

## Installation

```bash
pip install pawkbroker-verify
```

## Quick Start

```python
from pawkbroker_verify import (
    decode_stamp,
    decode_bag_code,
    decode_watch_serial,
    coin_melt_quote,
    metal_melt_quote,
)

# 1. FTC jewelry stamp
print(decode_stamp("1/20 14K GF"))

# 2. Luxury bag date code
print(decode_bag_code("louis-vuitton", "VI1925"))
print(decode_bag_code("hermes", "K", shape="none"))

# 3. Vintage watch serial
print(decode_watch_serial("rolex", "M123456"))
print(decode_watch_serial("seiko", "7N1234"))

# 4. US statutory silver coin melt (caller-supplied silver spot USD/troy oz)
print(coin_melt_quote("morgan-dollar", spot_usd_per_troy_oz=32.50, count=5))

# 5. Scrap gold melt + pawn LTV band (caller-supplied gold spot USD/troy oz)
print(metal_melt_quote(weight=10.0, purity="14k", spot_usd_per_troy_oz=2800.0, unit="gram"))
```

## CLI Usage

```bash
pawkbroker-verify stamp "14K 585"
pawkbroker-verify bag louis-vuitton VI1925
pawkbroker-verify bag hermes K --shape square
pawkbroker-verify watch rolex M123456
pawkbroker-verify coin washington-quarter --count 4 --spot 32.00
pawkbroker-verify melt --weight 10 --unit gram --purity 14k --spot 2800
```

## Educational Disclaimer

All outputs are **informational educational references** derived from US statutory specifications (NIST Handbook 44, FTC 16 CFR Part 23, US Coinage Acts) and published collector/reseller charts. Nothing in this library constitutes official brand authentication, a formal appraisal, a guaranteed purchase or loan offer, or legal/financial advice.

## License

MIT © 2026 Known by One, LLC ([pawkbroker.com](https://pawkbroker.com/))
