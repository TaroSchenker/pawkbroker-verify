"""Command-line interface for pawkbroker-verify."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import (
    __version__,
    coin_melt_quote,
    decode_bag_code,
    decode_stamp,
    decode_watch_serial,
    metal_melt_quote,
)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pawkbroker-verify",
        description="Offline FTC jewelry stamp decoder, luxury bag & vintage watch serial reference, and US silver coin melt & pawn LTV calculator (caller-supplied spot only).",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    sp_stamp = sub.add_parser("stamp", help="Decode an FTC jewelry hallmark/purity stamp")
    sp_stamp.add_argument("text", help="Stamp string, e.g. '14K', '1/20 12K GF', '925', 'PT950'")

    sp_bag = sub.add_parser("bag", help="Decode a luxury bag date code or tag format")
    sp_bag.add_argument("brand", choices=["louis-vuitton", "chanel", "hermes", "gucci", "coach"])
    sp_bag.add_argument("code", help="Stamped code, e.g. VI1925, 21045678, K, 443497 520981, F5D-9966")
    sp_bag.add_argument("--shape", choices=["none", "circle", "square"], default="none", help="Hermes stamp shape")

    sp_watch = sub.add_parser("watch", help="Decode a vintage watch serial reference")
    sp_watch.add_argument("brand", choices=["rolex", "omega", "seiko"])
    sp_watch.add_argument("serial", help="Serial number, e.g. M123456, 48123456, 7N1234")
    sp_watch.add_argument("--place", choices=["movement", "case"], default="movement", help="Omega serial location")

    sp_coin = sub.add_parser("coin", help="Calculate US statutory silver coin melt & pawn LTV")
    sp_coin.add_argument("coin_id", help="Coin id, e.g. roosevelt-dime, washington-quarter, kennedy-40, morgan-dollar, face-90")
    sp_coin.add_argument("--count", type=float, default=1.0, help="Number of coins (or $ face value for face-90)")
    sp_coin.add_argument("--spot", type=float, required=True, help="Caller-supplied silver spot price in USD per troy oz")

    sp_melt = sub.add_parser("melt", help="Calculate precious-metal melt & pawn LTV from caller-supplied spot")
    sp_melt.add_argument("--weight", type=float, required=True, help="Weight of piece")
    sp_melt.add_argument("--unit", default="gram", choices=["gram", "pennyweight", "ounce", "kitchen_ounce", "pound"])
    sp_melt.add_argument("--purity", required=True, help="Purity key (e.g. 14k, 18k, sterling_silver, platinum_950)")
    sp_melt.add_argument("--spot", type=float, required=True, help="Caller-supplied metal spot price in USD per troy oz")

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "stamp":
            result = decode_stamp(args.text)
        elif args.command == "bag":
            result = decode_bag_code(args.brand, args.code, shape=args.shape)
        elif args.command == "watch":
            result = decode_watch_serial(args.brand, args.serial, place=args.place)
        elif args.command == "coin":
            result = coin_melt_quote(args.coin_id, spot_usd_per_troy_oz=args.spot, count=args.count)
        elif args.command == "melt":
            result = metal_melt_quote(
                weight=args.weight,
                purity=args.purity,
                spot_usd_per_troy_oz=args.spot,
                unit=args.unit,
            )
        else:
            parser.error("Unknown command")
            return 2
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
