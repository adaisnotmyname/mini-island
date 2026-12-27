# Mini Island

Prototipe aplikasi bergaya **Dynamic Island / Poni** untuk **Windows** dan **Android** (MVP).

> Status: prototipe awal. Fokus ke overlay "island" + panel cepat, bukan klon penuh Poni.

## Struktur repo

- `windows/` — prototipe Windows (Python + Tkinter)
- `android/` — prototipe Android (Kotlin, overlay service)

## Windows (bisa langsung dijalankan)

### Fitur MVP
- Island/pill kecil selalu di atas (top-center)
- Jam & tanggal update otomatis
- Klik untuk buka/tutup panel cepat
- To-do sederhana (tersimpan lokal ke `windows/island_data.json`)
- `Esc` untuk keluar

### Jalankan
```powershell
python windows/island.py
```
Atau double-click `windows/run.bat`.

## Android (buka di Android Studio)

### Fitur MVP
- Minta izin "Display over other apps"
- Start/Stop overlay island
- Overlay jam mengambang di atas layar
- Tap untuk expand/collapse, bisa diseret

### Build
1. Buka folder `android/` di Android Studio
2. Sync Gradle
3. Jalankan ke perangkat Android (minSdk 26 / Android 8+)
4. Aktifkan izin overlay lalu tekan **Start Island**

## Ide pengembangan berikutnya
- Windows: media now-playing, pomodoro, tray icon, notifikasi, animasi
- Android: notifikasi/media nyata (`NotificationListenerService`), gaya island lebih dinamis
- Keduanya: sinkron "Sambung HP" via Wi-Fi lokal (WebSocket)

## Lisensi
Belum ditentukan (tambahkan lisensi sesuai kebutuhan).
