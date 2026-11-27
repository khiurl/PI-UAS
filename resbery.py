
from gpiozero import LED, DigitalOutputDevice, DigitalInputDevice
from time import sleep, monotonic

# Tambahan untuk koneksi ke backend Node.js
import json
import urllib.request
import urllib.error


# ==========================================
# SMART PARKING IoT
# Raspberry Pi 3B+
# 2 Slot Parkir - 2 HC-SR04 - 4 LED
# ==========================================


# ==========================================
# KONFIGURASI
# ==========================================

BATAS_JARAK = 50.0  # cm
INTERVAL = 0.5      # detik
TIMEOUT = 0.03      # 30 ms

# IP laptop yang menjalankan server.js
API_URL = "http://172.17.32.89:3000"


# ==========================================
# SENSOR HC-SR04
# Menggunakan nomor GPIO (BCM)
# ==========================================

# Slot A01
trig_a01 = DigitalOutputDevice(23)
echo_a01 = DigitalInputDevice(24)

# Slot A02
trig_a02 = DigitalOutputDevice(17)
echo_a02 = DigitalInputDevice(27)


# ==========================================
# LED
# ==========================================

# Slot A01
led_merah_a01 = LED(25)
led_hijau_a01 = LED(5)

# Slot A02
led_merah_a02 = LED(26)
led_hijau_a02 = LED(6)


# ==========================================
# FUNGSI MEMBACA JARAK
# ==========================================

def baca_jarak(trig, echo):

    # Pastikan TRIG LOW
    trig.off()
    sleep(0.000002)

    # Kirim pulsa TRIG 10 mikrodetik
    trig.on()
    sleep(0.00001)
    trig.off()

    # Tunggu sinyal ECHO HIGH
    waktu_mulai = monotonic()

    while echo.value == 0:

        if monotonic() - waktu_mulai > TIMEOUT:
            return None

    # Catat waktu awal pulsa HIGH
    waktu_awal = monotonic()

    # Tunggu sinyal ECHO LOW
    while echo.value == 1:

        if monotonic() - waktu_awal > TIMEOUT:
            return None

    # Hitung durasi pulsa
    waktu_akhir = monotonic()
    durasi = waktu_akhir - waktu_awal

    # Kecepatan suara = 343 m/s
    # Jarak dalam cm = durasi * 34300 / 2
    jarak = (durasi * 34300) / 2

    return jarak


# ==========================================
# FUNGSI STATUS PARKIR
# ==========================================

def proses_slot(nama, jarak, led_merah, led_hijau):

    if jarak is None:

        led_merah.off()
        led_hijau.off()

        print(f"{nama}: Sensor tidak terbaca")

        return "ERROR"

    print(f"{nama}: Jarak {jarak:.2f} cm")

    if jarak <= BATAS_JARAK:

        led_merah.on()
        led_hijau.off()

        print(f"{nama}: PARKIR TERISI")

        return "TERISI"

    else:

        led_merah.off()
        led_hijau.on()

        print(f"{nama}: PARKIR KOSONG")

        return "KOSONG"


# ==========================================
# FUNGSI MENGIRIM DATA KE BACKEND NODE.JS
# ==========================================

def kirim_data(id_slot, jarak):

    # Jika sensor tidak terbaca,
    # jangan mengirim data yang tidak valid.
    if jarak is None:

        print(f"{id_slot}: Data sensor tidak dikirim")

        return

    # Format harus sesuai dengan server.js
    data = {
        "distance": round(jarak, 2)
    }

    # Endpoint API
    url = f"{API_URL}/api/parking/{id_slot}"

    # Ubah data menjadi JSON
    body = json.dumps(data).encode("utf-8")

    # Buat HTTP POST request
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=3
        ) as response:

            hasil = json.loads(
                response.read().decode("utf-8")
            )

            if hasil.get("success"):

                print(
                    f"{id_slot}: Data berhasil dikirim ke server"
                )

            else:

                print(
                    f"{id_slot}: Server menolak data"
                )

    except urllib.error.HTTPError as error:

        print(
            f"{id_slot}: HTTP Error {error.code}"
        )

    except urllib.error.URLError as error:

        print(
            f"{id_slot}: Gagal terhubung ke server - {error.reason}"
        )

    except Exception as error:

        print(
            f"{id_slot}: Kesalahan pengiriman - {error}"
        )


# ==========================================
# PROGRAM UTAMA
# ==========================================

try:

    print("SMART PARKING RASPBERRY PI 3B+")
    print("Sistem mulai berjalan...")
    print(f"Backend Node.js: {API_URL}")
    print("--------------------------------")

    while True:

        # ==================================
        # SENSOR A01
        # ==================================

        jarak_a01 = baca_jarak(
            trig_a01,
            echo_a01
        )

        status_a01 = proses_slot(
            "A01",
            jarak_a01,
            led_merah_a01,
            led_hijau_a01
        )

        # Kirim data A01 ke backend
        kirim_data(
            "A01",
            jarak_a01
        )

        # Jeda antar sensor
        sleep(0.06)

        # ==================================
        # SENSOR A02
        # ==================================

        jarak_a02 = baca_jarak(
            trig_a02,
            echo_a02
        )

        status_a02 = proses_slot(
            "A02",
            jarak_a02,
            led_merah_a02,
            led_hijau_a02
        )

        # Kirim data A02 ke backend
        kirim_data(
            "A02",
            jarak_a02
        )

        # ==================================
        # RINGKASAN
        # ==================================

        print("--------------------------------")
        print(f"Status A01: {status_a01}")
        print(f"Status A02: {status_a02}")
        print("--------------------------------")

        sleep(INTERVAL)


except KeyboardInterrupt:

    print("\nProgram dihentikan.")


finally:

    # Matikan semua LED
    led_merah_a01.off()
    led_hijau_a01.off()

    led_merah_a02.off()
    led_hijau_a02.off()

    # Tutup semua perangkat GPIO
    trig_a01.close()
    echo_a01.close()

    trig_a02.close()
    echo_a02.close()

    led_merah_a01.close()
    led_hijau_a01.close()

    led_merah_a02.close()
    led_hijau_a02.close()

    print("GPIO berhasil dibersihkan.")
