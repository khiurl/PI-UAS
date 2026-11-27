
const express = require("express");
const http = require("http");
const { Server } = require("socket.io");
const cors = require("cors");

const app = express();
const server = http.createServer(app);
const io = new Server(server);  

const PORT = 3000;
const AMBANG_CM = 50    ;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static("public"));

// Data awal slot parkir
const slots = [
    {
        id: "A01",
        distance: 50.4,
        status: "kosong",
        lastUpdate: new Date().toISOString()
    },
    {
        id: "A02",
        distance: 15.2,
        status: "terisi",
        lastUpdate: new Date().toISOString()
    }
];

// Fungsi memperbarui slot
function updateSlot(id, distance) {
    const slot = slots.find(item => item.id === id);

    if (!slot) {
        return null;
    }

    slot.distance = distance;

    slot.status = distance <= AMBANG_CM
        ? "terisi"
        : "kosong";

    slot.lastUpdate = new Date().toISOString();

    // Kirim perubahan ke semua dashboard
    io.emit("parking-update", slots);

    return slot;
}

// API GET semua slot
app.get("/api/parking", (req, res) => {
    res.json({
        success: true,
        data: slots
    });
});

// API GET satu slot
app.get("/api/parking/:id", (req, res) => {
    const slot = slots.find(
        item => item.id === req.params.id
    );

    if (!slot) {
        return res.status(404).json({
            success: false,
            message: "Slot tidak ditemukan"
        });
    }

    res.json({
        success: true,
        data: slot
    });
});

// API POST data sensor
app.post("/api/parking/:id", (req, res) => {
    const { distance } = req.body;

    if (
        typeof distance !== "number" ||
        !Number.isFinite(distance) ||
        distance < 2 ||
        distance > 400
    ) {
        return res.status(400).json({
            success: false,
            message: "Jarak harus berupa angka antara 2-400 cm"
        });
    }

    const updatedSlot = updateSlot(
        req.params.id,
        distance
    );

    if (!updatedSlot) {
        return res.status(404).json({
            success: false,
            message: "Slot tidak ditemukan"
        });
    }

    res.json({
        success: true,
        message: "Data sensor berhasil diperbarui",
        data: updatedSlot
    });
});

// Socket.IO
io.on("connection", socket => {
    console.log("Dashboard terhubung:", socket.id);

    // Kirim data awal
    socket.emit("parking-update", slots);

    socket.on("disconnect", () => {
        console.log("Dashboard terputus:", socket.id);
    });
});

// Jalankan server
server.listen(PORT, "0.0.0.0", () => {
    console.log("--------------------------------");
    console.log("SMART PARKING BACKEND");
    console.log(`Server: http://localhost:${PORT}`);
    console.log("--------------------------------");
});
