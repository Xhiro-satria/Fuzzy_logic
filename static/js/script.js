document.addEventListener("DOMContentLoaded", () => {
    const studioList = document.getElementById("studio-list");
    const form = document.getElementById("studio-form");
    const clientErrorBox = document.getElementById("client-error-box");

    if (!studioList || !form) {
        return;
    }

    function updateRowLabels() {
        const rows = studioList.querySelectorAll(".studio-row");
        rows.forEach((row, idx) => {
            row.dataset.index = String(idx + 1);
            const title = row.querySelector(".row-title");
            if (title) {
                title.textContent = `Alternatif #${idx + 1}`;
            }
            const removeBtn = row.querySelector(".btn-remove");
            if (removeBtn) {
                removeBtn.disabled = rows.length <= 2;
                removeBtn.style.opacity = rows.length <= 2 ? "0.45" : "1";
                removeBtn.style.cursor = rows.length <= 2 ? "not-allowed" : "pointer";
            }
        });
    }

    studioList.addEventListener("click", (event) => {
        const target = event.target;
        if (target.classList.contains("btn-remove")) {
            const rows = studioList.querySelectorAll(".studio-row");
            if (rows.length <= 2) {
                return;
            }
            const row = target.closest(".studio-row");
            if (row) {
                row.remove();
                updateRowLabels();
            }
        }
    });

    form.addEventListener("submit", (event) => {
        const rows = studioList.querySelectorAll(".studio-row");
        const errors = [];

        if (rows.length < 2) {
            errors.push("Minimal harus ada 2 alternatif photo studio.");
        }

        rows.forEach((row, index) => {
            const label = `Alternatif #${index + 1}`;
            const nama = row.querySelector('input[name="nama[]"]').value.trim();
            const hargaVal = row.querySelector('input[name="harga[]"]').value.trim();
            const jarakVal = row.querySelector('input[name="jarak[]"]').value.trim();
            const kualitasVal = row.querySelector('input[name="kualitas[]"]').value.trim();
            const waktuVal = row.querySelector('input[name="waktu[]"]').value.trim();

            if (!nama) {
                errors.push(`${label}: Nama studio tidak boleh kosong.`);
            }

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

    updateRowLabels();
});
