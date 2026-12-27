# Mini Island (Android prototype)

Prototipe Android sederhana bergaya "Dynamic Island" / Poni: menampilkan overlay mengambang di bagian atas layar dengan jam, dan bisa di-tap untuk membuka panel cepat.

## Isi proyek
- `app/src/main/java/com/example/island/MainActivity.kt` — layar utama untuk memberi izin overlay dan start/stop island.
- `app/src/main/java/com/example/island/IslandOverlayService.kt` — foreground service yang menggambar overlay (jam + panel cepat), bisa diseret dan di-tap.
- `app/src/main/AndroidManifest.xml` — permission overlay + deklarasi service.

## Cara build (butuh Android Studio / Android SDK)
1. Buka folder `island-android` di **Android Studio**.
2. Biarkan Gradle sync (Android Studio akan mengunduh Gradle wrapper/deps yang dibutuhkan).
3. Jalankan ke perangkat Android (minSdk 26 / Android 8+).
4. Di app: tekan **"1. Beri izin tampil di atas aplikasi"** → aktifkan izin untuk Mini Island.
5. Tekan **"2. Start Island"**. Island akan muncul di atas layar.
6. Tap island untuk expand/collapse. Tekan **Stop Island** untuk menutup.

## Catatan
- Ini MVP/prototipe: fokus ke overlay island + jam + panel cepat.
- Untuk fitur penuh seperti Poni (notifikasi media nyata, lirik, integrasi notif app lain, sinkron ke PC), perlu:
  - `NotificationListenerService` untuk baca notifikasi/media,
  - izin tambahan,
  - channel komunikasi ke app desktop (WebSocket/local network).
- Di Android 14+ ada aturan foreground service type; manifest sudah men-set `specialUse` untuk kasus overlay ini, tapi untuk rilis Play Store perlu penyesuaian kebijakan.
