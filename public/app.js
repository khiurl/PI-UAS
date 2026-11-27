
const socket = io();

const parkingGrid = document.getElementById("parkingGrid");

// Fungsi menampilkan dashboard
function renderDashboard(slots) {
    const available = slots.filter(
        slot => slot.status === "kosong"
    ).length;

    const occupied = slots.filter(
        slot => slot.status === "terisi"
    ).length;

    document.getElementById("totalSlots").textContent =
        slots.length;

    document.getElementById("availableSlots").textContent =
        available;

    document.getElementById("occupiedSlots").textContent =
        occupied;

    document.getElementById("lastUpdate").textContent =
        new Date().toLocaleTimeString("id-ID");

    parkingGrid.innerHTML = slots.map(slot => {
        const isOccupied = slot.status === "terisi";

        const distance = slot.distance === null
            ? "--"
            : `${Number(slot.distance).toFixed(1)} cm`;

        return `
            <article class="slot-card ${
                isOccupied ? "occupied" : "available"
            }">

                <div class="slot-top">
                    <span class="slot-name">
                        ${slot.id}
                    </span>

                    <span class="status-badge">
                        ${slot.status.toUpperCase()}
                    </span>
                </div>

                <div class="car-area">
                    <span class="car-icon">🚗</span>
                </div>

                <div class="slot-details">
                    <span>Jarak Sensor</span>
                    <strong>${distance}</strong>
                </div>

                <div class="slot-actions">
                    <button
                        class="btn-blue"
                        onclick="simulasi('${slot.id}', 15)">
                        Simulasi Terisi
                    </button>

                    <button
                        class="btn-light"
                        onclick="simulasi('${slot.id}', 50)">
                        Simulasi Kosong
                    </button>
                </div>
            </article>
        `;
    }).join("");
}

// Ambil data awal dari backend
async function ambilData() {
    try {
        const response = await fetch("/api/parking");

        if (!response.ok) {
            throw new Error("Gagal mengambil data API");
        }

        const result = await response.json();

        if (result.success) {
            renderDashboard(result.data);
        }

    } catch (error) {
        console.error("Gagal mengambil data:", error);

        parkingGrid.innerHTML = `
            <p class="error-message">
                Gagal terhubung ke backend.
                Pastikan server.js sedang berjalan.
            </p>
        `;
    }
}

// Terima update real-time dari backend
socket.on("parking-update", slots => {
    renderDashboard(slots);
});

// Simulasi data sensor melalui API
async function simulasi(id, distance) {
    try {
        const response = await fetch(
            `/api/parking/${id}`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ distance })
            }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            alert(result.message || "Gagal memperbarui data");
        }

    } catch (error) {
        console.error("Gagal mengirim simulasi:", error);

        alert("Tidak dapat terhubung ke backend");
    }
}

// Jalankan saat halaman dibuka
ambilData();
    