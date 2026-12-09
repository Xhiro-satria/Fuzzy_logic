document.addEventListener("DOMContentLoaded", () => {
    const studioList = document.getElementById("studio-list");
    const form = document.getElementById("studio-form");
    const clientErrorBox = document.getElementById("client-error-box");

    if (!studioList || !form) {
        return;
    }

    form.addEventListener("submit", (event) => {
        const rows = studioList.querySelectorAll(".studio-card");
        const errors = [];

        rows.forEach((row, index) => {
            const titleEl = row.querySelector(".row-title");
            const label = titleEl ? titleEl.textContent.trim() : `Alternatif #${index + 1}`;
            const hargaVal = row.querySelector('input[name="harga[]"]').value.trim();
            const jarakVal = row.querySelector('input[name="jarak[]"]').value.trim();
            const kualitasVal = row.querySelector('input[name="kualitas[]"]').value.trim();
            const waktuVal = row.querySelector('input[name="waktu[]"]').value.trim();

            const harga = Number(hargaVal);
            if (hargaVal === "" || Number.isNaN(harga) || harga < 0) {
                errors.push(`${label}: Harga harus berupa angka dan tidak boleh negatif.`);
            }

            const jarak = Number(jarakVal);
            if (jarakVal === "" || Number.isNaN(jarak) || jarak < 0) {
                errors.push(`${label}: Jarak harus berupa angka dan tidak boleh negatif.`);
            }

            const kualitas = Number(kualitasVal);
            if (kualitasVal === "" || Number.isNaN(kualitas) || kualitas < 1 || kualitas > 5) {
                errors.push(`${label}: Kualitas foto harus berada pada rentang 1 sampai 5.`);
            }

            const waktu = Number(waktuVal);
            if (waktuVal === "" || Number.isNaN(waktu) || waktu < 0) {
                errors.push(`${label}: Waktu foto harus berupa angka dan tidak boleh negatif.`);
            }
        });

        if (errors.length > 0) {
            event.preventDefault();
            clientErrorBox.innerHTML = `
                <strong>Periksa kembali input Anda:</strong>
                <ul>${errors.map((err) => `<li>${err}</li>`).join("")}</ul>
            `;
            clientErrorBox.classList.remove("hidden");
            clientErrorBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
        } else {
            clientErrorBox.classList.add("hidden");
            clientErrorBox.innerHTML = "";
        }
    });
});
