"""Backend Flask untuk aplikasi SPK Photo Studio metode Fuzzy Tsukamoto."""

from typing import Any, Dict, List, Tuple
from flask import Flask, render_template, request

from fuzzy import rank_studios

app = Flask(__name__)


@app.template_filter("rupiah")
def format_rupiah(value: float) -> str:
    """Memformat angka menjadi format ribuan Indonesia, misal 35000 -> 35.000."""
    rounded = round(float(value))
    return f"{rounded:,}".replace(",", ".")


@app.template_filter("num")
def format_number(value: float, decimals: int = 4) -> str:
    """Memformat angka desimal dengan menghapus nol berlebih di belakang koma."""
    if value is None:
        return "-"
    formatted = f"{float(value):.{decimals}f}"
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return formatted


def parse_and_validate_studios(
    form_data: Any,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, str]], List[str]]:
    """Mengambil dan memvalidasi input alternatif studio dari form."""
    names = form_data.getlist("nama[]")
    prices = form_data.getlist("harga[]")
    distances = form_data.getlist("jarak[]")
    qualities = form_data.getlist("kualitas[]")
    durations = form_data.getlist("waktu[]")

    row_count = max(
        len(names), len(prices), len(distances), len(qualities), len(durations), 0
    )

    raw_rows: List[Dict[str, str]] = []
    valid_studios: List[Dict[str, Any]] = []
    errors: List[str] = []

    if row_count < 2:
        errors.append("Masukkan minimal 2 alternatif photo studio untuk dibandingkan.")

    for i in range(row_count):
        nama = (names[i] if i < len(names) else "").strip()
        harga_str = (prices[i] if i < len(prices) else "").strip()
        jarak_str = (distances[i] if i < len(distances) else "").strip()
        kualitas_str = (qualities[i] if i < len(qualities) else "").strip()
        waktu_str = (durations[i] if i < len(durations) else "").strip()

        raw_rows.append(
            {
                "nama": nama,
                "harga": harga_str,
                "jarak": jarak_str,
                "kualitas": kualitas_str,
                "waktu": waktu_str,
            }
        )

        row_label = f"Alternatif #{i + 1}"
        if not nama:
            errors.append(f"{row_label}: Nama studio tidak boleh kosong.")

        try:
            harga = float(harga_str)
            if harga < 0:
                errors.append(f"{row_label}: Harga tidak boleh negatif.")
        except ValueError:
            errors.append(f"{row_label}: Harga harus berupa angka yang valid.")
            harga = 0.0

        try:
            jarak = float(jarak_str)
            if jarak < 0:
                errors.append(f"{row_label}: Jarak tidak boleh negatif.")
        except ValueError:
            errors.append(f"{row_label}: Jarak harus berupa angka yang valid.")
            jarak = 0.0

        try:
            kualitas = float(kualitas_str)
            if kualitas < 1 or kualitas > 5:
                errors.append(
                    f"{row_label}: Kualitas foto harus berada pada rentang 1 sampai 5."
                )
        except ValueError:
            errors.append(f"{row_label}: Kualitas foto harus berupa angka (1-5).")
            kualitas = 0.0

        try:
            waktu = float(waktu_str)
            if waktu < 0:
                errors.append(f"{row_label}: Waktu foto tidak boleh negatif.")
        except ValueError:
            errors.append(f"{row_label}: Waktu foto harus berupa angka yang valid.")
            waktu = 0.0

        valid_studios.append(
            {
                "nama": nama,
                "harga": harga,
                "jarak": jarak,
                "kualitas": kualitas,
                "waktu": waktu,
            }
        )

    return valid_studios, raw_rows, errors


@app.route("/", methods=["GET"])
def index():
    """Menampilkan halaman utama berisi form input 4 alternatif studio."""
    empty_rows = [
        {"nama": "", "harga": "", "jarak": "", "kualitas": "", "waktu": ""}
        for _ in range(4)
    ]
    return render_template("index.html", rows=empty_rows, errors=[])


@app.route("/hitung", methods=["POST"])
def hitung():
    """Memproses input studio menggunakan metode Fuzzy Tsukamoto."""
    studios, raw_rows, errors = parse_and_validate_studios(request.form)

    if errors:
        if len(raw_rows) < 2:
            while len(raw_rows) < 2:
                raw_rows.append(
                    {"nama": "", "harga": "", "jarak": "", "kualitas": "", "waktu": ""}
                )
        return render_template("index.html", rows=raw_rows, errors=errors), 400

    try:
        results = rank_studios(studios)
    except ZeroDivisionError as exc:
        return (
            render_template("index.html", rows=raw_rows, errors=[str(exc)]),
            400,
        )

    return render_template("result.html", results=results)


if __name__ == "__main__":
    app.run(debug=True)
