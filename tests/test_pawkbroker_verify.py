"""Unit tests for pawkbroker_verify."""

from __future__ import annotations

import datetime as dt
import io
import json
import unittest
from contextlib import redirect_stdout

from pawkbroker_verify import (
    DISCLAIMER,
    TROY_OZ_TO_GRAMS,
    coin_melt_quote,
    coins_melt_quote,
    decode_bag_code,
    decode_chanel,
    decode_coach,
    decode_gucci,
    decode_hermes,
    decode_louis_vuitton,
    decode_omega,
    decode_rolex,
    decode_seiko,
    decode_stamp,
    decode_watch_serial,
    estimate_pawn_ltv,
    filled_gold_quote,
    from_grams,
    list_silver_coins,
    metal_melt_quote,
    to_grams,
)
from pawkbroker_verify.cli import main as cli_main


class TestStamps(unittest.TestCase):
    def test_solid_gold_dedup_14k_585(self):
        res = decode_stamp("14K 585")
        self.assertEqual(res["status"], "decoded")
        self.assertEqual(len(res["readings"]), 1)
        self.assertEqual(res["readings"][0]["metal"], "gold")
        self.assertAlmostEqual(res["readings"][0]["purity"], 0.585)
        self.assertEqual(res["disclaimer"], DISCLAIMER)

    def test_japanese_karat_first(self):
        res = decode_stamp("K18")
        self.assertEqual(res["readings"][0]["name"], "18k gold")
        self.assertAlmostEqual(res["readings"][0]["purity"], 0.75)

    def test_gold_filled_and_vermeil(self):
        gf = decode_stamp("1/20 12K GF")
        self.assertEqual(gf["readings"][0]["coating"], "gold-filled")
        self.assertAlmostEqual(gf["readings"][0]["share"], 0.05)
        self.assertEqual(gf["readings"][0]["karat"], 12)

        ver = decode_stamp("18K VERMEIL")
        self.assertEqual(len(ver["readings"]), 2)
        self.assertEqual(ver["readings"][1]["name"], "Sterling silver")

    def test_platinum_iridium_and_base_metals(self):
        pt = decode_stamp("10% IRID PLAT")
        self.assertEqual(pt["readings"][0]["metal"], "platinum")
        self.assertAlmostEqual(pt["readings"][0]["purity"], 0.90)

        ss = decode_stamp("SS CZ")
        self.assertEqual(ss["readings"][0]["name"], "Stainless steel")
        self.assertTrue(any("cubic zirconia" in n.lower() for n in ss["notes"]))

    def test_filled_gold_quote(self):
        q = filled_gold_quote(grams=20.0, share=0.05, karat=14, spot_usd_per_troy_oz=3110.34768)
        self.assertAlmostEqual(q["layer_grams"], 1.0)
        self.assertAlmostEqual(q["pure_grams"], 0.585)
        self.assertAlmostEqual(q["melt_usd"], 58.50)


class TestBagCodes(unittest.TestCase):
    def test_louis_vuitton_eras(self):
        r80 = decode_louis_vuitton("861TH")
        self.assertEqual(r80["status"], "read")
        self.assertEqual(r80["readings"][0]["headline"], "January 1986")

        r95 = decode_louis_vuitton("VI1925")
        self.assertEqual(r95["readings"][0]["headline"], "December 1995")

        r18 = decode_louis_vuitton("SD2118")
        self.assertEqual(r18["readings"][0]["headline"], "Week 21 of 2018")

        r22 = decode_louis_vuitton("SD2212")
        self.assertEqual(r22["status"], "unmatched")

    def test_chanel_series_and_plate(self):
        c21 = decode_chanel("21045678")
        self.assertEqual(c21["status"], "read")
        self.assertEqual(c21["readings"][0]["headline"], "2014 to 2016")

        plate = decode_chanel("E34K9P12")
        self.assertEqual(plate["status"], "unmatched")

    def test_hermes_shapes(self):
        plain_k = decode_hermes("K", shape="none")
        self.assertEqual(plain_k["status"], "read")
        self.assertEqual([r["headline"] for r in plain_k["readings"]], ["1955", "2025"])

        sq_r = decode_hermes("R", shape="square")
        self.assertEqual(sq_r["readings"][0]["headline"], "2014")

        sq_z = decode_hermes("Z", shape="square")
        self.assertEqual(sq_z["status"], "unmatched")

    def test_gucci_and_coach(self):
        g = decode_gucci("443497 520981")
        self.assertEqual(g["status"], "read")
        self.assertIn("GG Marmont", g["readings"][0]["lines"][1])

        co = decode_coach("J1373-F15034", current_year=2026)
        self.assertEqual(co["status"], "read")
        self.assertEqual(co["readings"][0]["headline"], "September 2013")
        self.assertTrue(any("Outlet" in line for line in co["readings"][0]["lines"]))

        disp = decode_bag_code("lv", "VI1925")
        self.assertEqual(disp["readings"][0]["headline"], "December 1995")


class TestWatchSerials(unittest.TestCase):
    def test_rolex(self):
        m = decode_rolex("M123456")
        self.assertEqual(m["status"], "dated")
        self.assertEqual(m["readings"][0]["from"], 2007)
        self.assertEqual(m["readings"][0]["to"], 2009)

        rnd = decode_rolex("7A2K9P1Q")
        self.assertEqual(rnd["status"], "undatable")

        ref = decode_rolex("116610LN")
        self.assertEqual(ref["status"], "unreadable")

    def test_omega(self):
        om = decode_omega("48123456")
        self.assertEqual(om["status"], "dated")
        self.assertEqual(om["readings"][0]["from"], 1985)

        post = decode_omega("84123456")
        self.assertEqual(post["status"], "undatable")

        cs = decode_omega("7123456", place="case")
        self.assertEqual(cs["readings"][0]["from"], 1925)

    def test_seiko(self):
        sk = decode_seiko("7N1234", today=dt.date(2026, 12, 16))
        self.assertEqual(sk["status"], "dated")
        self.assertIn(1977, sk["readings"][0]["candidate_years"])
        self.assertIn(2017, sk["readings"][0]["candidate_years"])

        cal = decode_watch_serial("seiko", "6309-7040")
        self.assertEqual(cal["status"], "unreadable")


class TestCoinsAndLtv(unittest.TestCase):
    def test_exact_conversions(self):
        self.assertAlmostEqual(to_grams(1.0, "ounce"), TROY_OZ_TO_GRAMS)
        self.assertAlmostEqual(from_grams(TROY_OZ_TO_GRAMS, "pennyweight"), 20.0)

    def test_silver_coin_melt_and_ltv(self):
        self.assertEqual(len(list_silver_coins()), 13)
        q = coin_melt_quote("washington-quarter", spot_usd_per_troy_oz=31.1034768, count=4)
        # 4 quarters = 22.5 g pure silver; at $1/g => $22.50 melt
        self.assertAlmostEqual(q["silver_grams"], 22.5)
        self.assertAlmostEqual(q["melt_usd"], 22.50)
        self.assertAlmostEqual(q["resale_low_usd"], 15.75)
        self.assertAlmostEqual(q["resale_high_usd"], 19.13)
        self.assertAlmostEqual(q["pawn_low_usd"], 6.30)
        self.assertAlmostEqual(q["pawn_high_usd"], 11.48)

    def test_kennedy_40_and_multi_line(self):
        k40 = coin_melt_quote("kennedy-40", spot_usd_per_troy_oz=31.1034768, count=10)
        self.assertAlmostEqual(k40["silver_grams"], 46.0)
        self.assertAlmostEqual(k40["melt_usd"], 46.0)

        combo = coins_melt_quote(
            [{"coin_id": "roosevelt-dime", "count": 10}, {"coin_id": "kennedy-40", "count": 1}],
            spot_usd_per_troy_oz=31.1034768,
        )
        self.assertAlmostEqual(combo["total_silver_grams"], 27.1)

    def test_metal_melt_and_bounds(self):
        gold = metal_melt_quote(weight=10.0, purity="14k", spot_usd_per_troy_oz=3110.34768, unit="gram")
        self.assertAlmostEqual(gold["pure_grams"], 5.85)
        self.assertAlmostEqual(gold["melt_usd"], 585.00)
        with self.assertRaises(ValueError):
            metal_melt_quote(weight=10.0, purity="14k", spot_usd_per_troy_oz=-5)
        with self.assertRaises(ValueError):
            estimate_pawn_ltv(float("nan"))


class TestCli(unittest.TestCase):
    def test_cli_commands(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["stamp", "14K"])
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["readings"][0]["name"], "14k gold")

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = cli_main(["coin", "morgan-dollar", "--count", "2", "--spot", "32.0"])
        self.assertEqual(rc2, 0)
        data2 = json.loads(buf2.getvalue())
        self.assertEqual(data2["coin_id"], "morgan-dollar")


if __name__ == "__main__":
    unittest.main()
