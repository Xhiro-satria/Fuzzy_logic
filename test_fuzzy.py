"""Pengujian unit dan integrasi untuk SPK Photo Studio Fuzzy Tsukamoto."""

import unittest
from unittest.mock import patch

from app import app
from fuzzy import evaluate_studio, fuzzify_alternative, rank_studios


class TestFuzzyTsukamoto(unittest.TestCase):
    """Menguji perhitungan Fuzzy Tsukamoto dan validasi Flask."""

    def test_four_studios_independent_calculation(self):
        """Menguji 4 data studio uji dari spesifikasi secara independen."""
        studios = [
            {"nama": "Kaliki Studio", "harga": 32000, "jarak": 5, "kualitas": 1, "waktu": 24},
            {"nama": "Vasco Studio", "harga": 36000, "jarak": 3, "kualitas": 5, "waktu": 12},
            {"nama": "Calista Studio", "harga": 50000, "jarak": 1, "kualitas": 5, "waktu": 16},
            {"nama": "Kuy Studio", "harga": 45000, "jarak": 2, "kualitas": 3, "waktu": 30},
        ]

        results = rank_studios(studios)
        by_name = {item["nama"]: item for item in results}

        # 1. Kaliki Studio: Harga=32000 (Murah=1, Mahal=0), Jarak=5 (Dekat=0, Jauh=1),
        #    Kualitas=1 (Rendah=1, Tinggi=0), Waktu=24 (Singkat=3/12=0.25, Lama=9/12=0.75)
        #    Aturan aktif:
        #    - R6 (Murah, Jauh, Lama, Rendah -> Rendah): alpha = min(1, 1, 0.75, 1) = 0.75, z = 100*(1-0.75) = 25
        #    - R8 (Murah, Jauh, Singkat, Rendah -> Rendah): alpha = min(1, 1, 0.25, 1) = 0.25, z = 100*(1-0.25) = 75
        #    Z = (0.75*25 + 0.25*75) / (0.75 + 0.25) = (18.75 + 18.75) / 1.0 = 37.5
        kaliki = by_name["Kaliki Studio"]
        self.assertAlmostEqual(kaliki["memberships"]["harga"]["Murah"], 1.0)
        self.assertAlmostEqual(kaliki["memberships"]["jarak"]["Jauh"], 1.0)
        self.assertAlmostEqual(kaliki["memberships"]["kualitas"]["Rendah"], 1.0)
        self.assertAlmostEqual(kaliki["memberships"]["waktu"]["Singkat"], 0.25)
        self.assertAlmostEqual(kaliki["memberships"]["waktu"]["Lama"], 0.75)
        self.assertAlmostEqual(kaliki["final_score"], 37.5, places=6)

        # 2. Vasco Studio: Harga=36000 (Murah=0.9, Mahal=0.1), Jarak=3 (Dekat=0.5, Jauh=0.5),
        #    Kualitas=5 (Rendah=0, Tinggi=1), Waktu=12 (Singkat=1, Lama=0)
        #    Aturan aktif:
        #    - R3  (Murah, Dekat, Singkat, Tinggi -> Tinggi): alpha = min(0.9, 0.5, 1, 1) = 0.5, z = 50
        #    - R7  (Murah, Jauh, Singkat, Tinggi -> Rendah): alpha = min(0.9, 0.5, 1, 1) = 0.5, z = 50
        #    - R11 (Mahal, Dekat, Singkat, Tinggi -> Rendah): alpha = min(0.1, 0.5, 1, 1) = 0.1, z = 90
        #    - R15 (Mahal, Jauh, Singkat, Tinggi -> Rendah): alpha = min(0.1, 0.5, 1, 1) = 0.1, z = 90
        #    Z = (0.5*50 + 0.5*50 + 0.1*90 + 0.1*90) / (0.5+0.5+0.1+0.1) = 68 / 1.2 = 56.6666667
        vasco = by_name["Vasco Studio"]
        self.assertAlmostEqual(vasco["memberships"]["harga"]["Murah"], 0.9)
        self.assertAlmostEqual(vasco["memberships"]["harga"]["Mahal"], 0.1)
        self.assertAlmostEqual(vasco["memberships"]["jarak"]["Dekat"], 0.5)
        self.assertAlmostEqual(vasco["memberships"]["jarak"]["Jauh"], 0.5)
        self.assertAlmostEqual(vasco["final_score"], 68.0 / 1.2, places=6)

        # 3. Calista Studio: Harga=50000 (Mahal=1), Jarak=1 (Dekat=1),
        #    Kualitas=5 (Tinggi=1), Waktu=16 (Singkat=11/12, Lama=1/12)
        #    Aturan aktif:
        #    - R9  (Mahal, Dekat, Lama, Tinggi -> Tinggi): alpha = 1/12, z = 100*(1/12)
        #    - R11 (Mahal, Dekat, Singkat, Tinggi -> Rendah): alpha = 11/12, z = 100*(1 - 11/12) = 100*(1/12)
        #    Z = ((1/12)*(100/12) + (11/12)*(100/12)) / 1.0 = 100/12 = 8.3333333
        calista = by_name["Calista Studio"]
        self.assertAlmostEqual(calista["memberships"]["waktu"]["Singkat"], 11.0 / 12.0)
        self.assertAlmostEqual(calista["memberships"]["waktu"]["Lama"], 1.0 / 12.0)
        self.assertAlmostEqual(calista["final_score"], 100.0 / 12.0, places=6)

        # 4. Kuy Studio: Harga=45000 (Mahal=1), Jarak=2 (Dekat=1),
        #    Kualitas=3 (Rendah=0.5, Tinggi=0.5), Waktu=30 (Singkat=0, Lama=1)
        #    Aturan aktif:
        #    - R9  (Mahal, Dekat, Lama, Tinggi -> Tinggi): alpha = 0.5, z = 50
        #    - R10 (Mahal, Dekat, Lama, Rendah -> Rendah): alpha = 0.5, z = 50
        #    Z = (0.5*50 + 0.5*50) / 1.0 = 50.0
        kuy = by_name["Kuy Studio"]
        self.assertAlmostEqual(kuy["final_score"], 50.0, places=6)

        # Verifikasi urutan ranking: Vasco (56.67) > Kuy (50.0) > Kaliki (37.5) > Calista (8.33)
        self.assertEqual(
            [item["nama"] for item in results],
            ["Vasco Studio", "Kuy Studio", "Kaliki Studio", "Calista Studio"],
        )
        self.assertEqual([item["rank"] for item in results], [1, 2, 3, 4])

    def test_zero_division_handling(self):
        """Memastikan kondisi Σα = 0 menghasilkan ZeroDivisionError yang informatif."""
        zero_memberships = {
            "harga": {"Murah": 0.0, "Mahal": 0.0},
            "jarak": {"Dekat": 0.0, "Jauh": 0.0},
            "kualitas": {"Rendah": 0.0, "Tinggi": 0.0},
            "waktu": {"Singkat": 0.0, "Lama": 0.0},
        }
        with patch("fuzzy.fuzzify_alternative", return_value=zero_memberships):
            with self.assertRaises(ZeroDivisionError) as ctx:
                evaluate_studio(
                    {"nama": "Studio Uji", "harga": 0, "jarak": 0, "kualitas": 1, "waktu": 0}
                )
            self.assertIn("Σα = 0", str(ctx.exception))

    def test_flask_routes_and_validation(self):
        """Menguji halaman utama, validasi input tidak valid, dan hasil perhitungan."""
        client = app.test_client()

        resp_home = client.get("/")
        self.assertEqual(resp_home.status_code, 200)
        body_home = resp_home.get_data(as_text=True)
        self.assertIn("SPK Photo Studio", body_home)
        self.assertIn("ALTERNATIF #1", body_home)
        self.assertIn("Kaliki Studio", body_home)
        self.assertIn("ALTERNATIF #2", body_home)
        self.assertIn("Vasco Studio", body_home)
        self.assertIn("ALTERNATIF #3", body_home)
        self.assertIn("Calista Studio", body_home)
        self.assertIn("ALTERNATIF #4", body_home)
        self.assertIn("Kuy Studio", body_home)
        self.assertLess(body_home.index("Kaliki Studio"), body_home.index("Vasco Studio"))
        self.assertLess(body_home.index("Vasco Studio"), body_home.index("Calista Studio"))
        self.assertLess(body_home.index("Calista Studio"), body_home.index("Kuy Studio"))
        self.assertNotIn('type="text"', body_home)
        self.assertNotIn("Tambah Alternatif", body_home)

        # Input tidak valid: kualitas 6 (> 5), harga negatif
        resp_invalid = client.post(
            "/hitung",
            data={
                "harga[]": ["-1000", "50000", "45000", "32000"],
                "jarak[]": ["2", "1", "2", "5"],
                "kualitas[]": ["6", "5", "3", "1"],
                "waktu[]": ["20", "16", "30", "24"],
            },
        )
        self.assertEqual(resp_invalid.status_code, 400)
        body_invalid = resp_invalid.get_data(as_text=True)
        self.assertIn("Harga tidak boleh negatif", body_invalid)
        self.assertIn("rentang 1 sampai 5", body_invalid)

        # Input valid sesuai urutan tetap: 1. Kaliki, 2. Vasco, 3. Calista, 4. Kuy
        resp_valid = client.post(
            "/hitung",
            data={
                "harga[]": ["32000", "36000", "50000", "45000"],
                "jarak[]": ["5", "3", "1", "2"],
                "kualitas[]": ["1", "5", "5", "3"],
                "waktu[]": ["24", "12", "16", "30"],
            },
        )
        self.assertEqual(resp_valid.status_code, 200)
        body_valid = resp_valid.get_data(as_text=True)
        self.assertIn("Vasco", body_valid)
        self.assertIn("56.6667", body_valid)
        self.assertIn("Peringkat 1", body_valid)
        self.assertIn("Grafik fungsi keanggotaan Harga", body_valid)
        self.assertIn("operator AND Zadeh", body_valid)
        self.assertIn("R16", body_valid)
        self.assertIn("NILAI CRISP", body_valid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
