"""  """"""Modul perhitungan Sistem Pendukung Keputusan metode Fuzzy Tsukamoto."""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class FuzzyRule:
    """Merepresentasikan satu aturan pada basis aturan Fuzzy Tsukamoto."""

    code: str
    harga: str
    jarak: str
    waktu: str
    kualitas: str
    output: str


RULES: List[FuzzyRule] = [
    FuzzyRule("R1", "Murah", "Dekat", "Lama", "Tinggi", "Tinggi"),
    FuzzyRule("R2", "Murah", "Dekat", "Lama", "Rendah", "Tinggi"),
    FuzzyRule("R3", "Murah", "Dekat", "Singkat", "Tinggi", "Tinggi"),
    FuzzyRule("R4", "Murah", "Dekat", "Singkat", "Rendah", "Rendah"),
    FuzzyRule("R5", "Murah", "Jauh", "Lama", "Tinggi", "Tinggi"),
    FuzzyRule("R6", "Murah", "Jauh", "Lama", "Rendah", "Rendah"),
    FuzzyRule("R7", "Murah", "Jauh", "Singkat", "Tinggi", "Rendah"),
    FuzzyRule("R8", "Murah", "Jauh", "Singkat", "Rendah", "Rendah"),
    FuzzyRule("R9", "Mahal", "Dekat", "Lama", "Tinggi", "Tinggi"),
    FuzzyRule("R10", "Mahal", "Dekat", "Lama", "Rendah", "Rendah"),
    FuzzyRule("R11", "Mahal", "Dekat", "Singkat", "Tinggi", "Rendah"),
    FuzzyRule("R12", "Mahal", "Dekat", "Singkat", "Rendah", "Rendah"),
    FuzzyRule("R13", "Mahal", "Jauh", "Lama", "Tinggi", "Rendah"),
    FuzzyRule("R14", "Mahal", "Jauh", "Lama", "Rendah", "Rendah"),
    FuzzyRule("R15", "Mahal", "Jauh", "Singkat", "Tinggi", "Rendah"),
    FuzzyRule("R16", "Mahal", "Jauh", "Singkat", "Rendah", "Rendah"),
]


def linear_descending(x: float, a: float, b: float) -> float:
    """Fungsi keanggotaan linear turun pada interval [a, b]."""
    if x <= a:
        return 1.0
    if x >= b:
        return 0.0
    return (b - x) / (b - a)


def linear_ascending(x: float, a: float, b: float) -> float:
    """Fungsi keanggotaan linear naik pada interval [a, b]."""
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    return (x - a) / (b - a)


def membership_harga(harga: float) -> Dict[str, float]:
    """Menghitung derajat keanggotaan kriteria Harga (Murah, Mahal)."""
    return {
        "Murah": linear_descending(harga, 35000.0, 45000.0),
        "Mahal": linear_ascending(harga, 35000.0, 45000.0),
    }


def membership_jarak(jarak: float) -> Dict[str, float]:
    """Menghitung derajat keanggotaan kriteria Jarak (Dekat, Jauh)."""
    return {
        "Dekat": linear_descending(jarak, 2.0, 4.0),
        "Jauh": linear_ascending(jarak, 2.0, 4.0),
    }


def membership_kualitas(kualitas: float) -> Dict[str, float]:
    """Menghitung derajat keanggotaan kriteria Kualitas Foto (Rendah, Tinggi)."""
    return {
        "Rendah": linear_descending(kualitas, 2.0, 4.0),
        "Tinggi": linear_ascending(kualitas, 2.0, 4.0),
    }


def membership_waktu(waktu: float) -> Dict[str, float]:
    """Menghitung derajat keanggotaan kriteria Waktu Foto (Singkat, Lama)."""
    return {
        "Singkat": linear_descending(waktu, 15.0, 27.0),
        "Lama": linear_ascending(waktu, 15.0, 27.0),
    }


def fuzzify_alternative(
    harga: float, jarak: float, kualitas: float, waktu: float
) -> Dict[str, Dict[str, float]]:
    """Melakukan fuzzifikasi seluruh kriteria untuk satu alternatif studio."""
    return {
        "harga": membership_harga(harga),
        "jarak": membership_jarak(jarak),
        "kualitas": membership_kualitas(kualitas),
        "waktu": membership_waktu(waktu),
    }


def inverse_output_z(output_label: str, alpha: float) -> float:
    """Menghitung nilai crisp z dari alpha-predikat menggunakan fungsi invers."""
    if output_label == "Rendah":
        return 100.0 * (1.0 - alpha)
    if output_label == "Tinggi":
        return 100.0 * alpha
    raise ValueError(f"Label output fuzzy tidak dikenal: {output_label}")


def build_membership_charts(
    harga: float,
    jarak: float,
    kualitas: float,
    waktu: float,
    memberships: Dict[str, Dict[str, float]],
) -> List[Dict[str, object]]:
    """Menyiapkan koordinat SVG untuk visualisasi fungsi keanggotaan linear."""
    x_left, x_right = 38.0, 296.0
    y_top, y_bottom = 18.0, 120.0

    def to_svg_x(val: float, x_min: float, x_max: float) -> float:
        clamped = max(x_min, min(x_max, val))
        return round(x_left + ((clamped - x_min) / (x_max - x_min)) * (x_right - x_left), 2)

    def to_svg_y(mu: float) -> float:
        return round(y_bottom - mu * (y_bottom - y_top), 2)

    specs = [
        {
            "title": "Harga (Rp)",
            "desc_label": "Murah",
            "asc_label": "Mahal",
            "a": 35000.0,
            "b": 45000.0,
            "a_text": "35.000",
            "b_text": "45.000",
            "x_min": 25000.0,
            "x_max": 55000.0,
            "value": harga,
            "value_text": f"{round(harga):,}".replace(",", "."),
            "mu_desc": memberships["harga"]["Murah"],
            "mu_asc": memberships["harga"]["Mahal"],
        },
        {
            "title": "Jarak (km)",
            "desc_label": "Dekat",
            "asc_label": "Jauh",
            "a": 2.0,
            "b": 4.0,
            "a_text": "2",
            "b_text": "4",
            "x_min": 0.0,
            "x_max": 6.0,
            "value": jarak,
            "value_text": f"{jarak:g}",
            "mu_desc": memberships["jarak"]["Dekat"],
            "mu_asc": memberships["jarak"]["Jauh"],
        },
        {
            "title": "Kualitas Foto (1–5)",
            "desc_label": "Rendah",
            "asc_label": "Tinggi",
            "a": 2.0,
            "b": 4.0,
            "a_text": "2",
            "b_text": "4",
            "x_min": 1.0,
            "x_max": 5.0,
            "value": kualitas,
            "value_text": f"{kualitas:g}",
            "mu_desc": memberships["kualitas"]["Rendah"],
            "mu_asc": memberships["kualitas"]["Tinggi"],
        },
        {
            "title": "Waktu Foto (menit)",
            "desc_label": "Singkat",
            "asc_label": "Lama",
            "a": 15.0,
            "b": 27.0,
            "a_text": "15",
            "b_text": "27",
            "x_min": 5.0,
            "x_max": 37.0,
            "value": waktu,
            "value_text": f"{waktu:g}",
            "mu_desc": memberships["waktu"]["Singkat"],
            "mu_asc": memberships["waktu"]["Lama"],
        },
    ]

    charts = []
    for s in specs:
        xa = to_svg_x(s["a"], s["x_min"], s["x_max"])
        xb = to_svg_x(s["b"], s["x_min"], s["x_max"])
        xv = to_svg_x(s["value"], s["x_min"], s["x_max"])
        charts.append(
            {
                "title": s["title"],
                "desc_label": s["desc_label"],
                "asc_label": s["asc_label"],
                "a_text": s["a_text"],
                "b_text": s["b_text"],
                "xa": xa,
                "xb": xb,
                "xv": xv,
                "value_text": s["value_text"],
                "mu_desc": s["mu_desc"],
                "mu_asc": s["mu_asc"],
                "y_desc": to_svg_y(s["mu_desc"]),
                "y_asc": to_svg_y(s["mu_asc"]),
                "desc_points": f"{x_left},{y_top} {xa},{y_top} {xb},{y_bottom} {x_right},{y_bottom}",
                "asc_points": f"{x_left},{y_bottom} {xa},{y_bottom} {xb},{y_top} {x_right},{y_top}",
            }
        )
    return charts


def evaluate_studio(studio: Dict[str, float]) -> Dict[str, object]:
    """Menghitung seluruh tahapan Fuzzy Tsukamoto untuk satu alternatif studio."""
    memberships = fuzzify_alternative(
        harga=float(studio["harga"]),
        jarak=float(studio["jarak"]),
        kualitas=float(studio["kualitas"]),
        waktu=float(studio["waktu"]),
    )

    rule_details = []
    total_alpha = 0.0
    total_alpha_z = 0.0

    for rule in RULES:
        mu_harga = memberships["harga"][rule.harga]
        mu_jarak = memberships["jarak"][rule.jarak]
        mu_waktu = memberships["waktu"][rule.waktu]
        mu_kualitas = memberships["kualitas"][rule.kualitas]

        alpha = min(mu_harga, mu_jarak, mu_waktu, mu_kualitas)
        is_active = alpha > 0.0
        z_value = inverse_output_z(rule.output, alpha) if is_active else None
        alpha_z = (alpha * z_value) if is_active and z_value is not None else 0.0

        total_alpha += alpha
        total_alpha_z += alpha_z

        rule_details.append(
            {
                "code": rule.code,
                "harga": rule.harga,
                "jarak": rule.jarak,
                "waktu": rule.waktu,
                "kualitas": rule.kualitas,
                "output": rule.output,
                "mu_harga": mu_harga,
                "mu_jarak": mu_jarak,
                "mu_waktu": mu_waktu,
                "mu_kualitas": mu_kualitas,
                "alpha": alpha,
                "is_active": is_active,
                "z": z_value,
                "alpha_z": alpha_z,
            }
        )

    if total_alpha == 0.0:
        raise ZeroDivisionError(
            f"Tidak ada aturan fuzzy yang aktif (Σα = 0) untuk studio '{studio['nama']}'."
        )

    final_score = total_alpha_z / total_alpha

    charts = build_membership_charts(
        harga=float(studio["harga"]),
        jarak=float(studio["jarak"]),
        kualitas=float(studio["kualitas"]),
        waktu=float(studio["waktu"]),
        memberships=memberships,
    )

    return {
        "nama": studio["nama"],
        "harga": float(studio["harga"]),
        "jarak": float(studio["jarak"]),
        "kualitas": float(studio["kualitas"]),
        "waktu": float(studio["waktu"]),
        "memberships": memberships,
        "charts": charts,
        "rules": rule_details,
        "total_alpha": total_alpha,
        "total_alpha_z": total_alpha_z,
        "final_score": final_score,
    }


def rank_studios(studios: List[Dict[str, float]]) -> List[Dict[str, object]]:
    """Menghitung skor Fuzzy Tsukamoto seluruh studio dan mengurutkannya dari tertinggi."""
    evaluated = [evaluate_studio(studio) for studio in studios]
    evaluated.sort(key=lambda item: item["final_score"], reverse=True)

    for index, item in enumerate(evaluated, start=1):
        item["rank"] = index
        item["status"] = f"Peringkat {index}"

    return evaluated
