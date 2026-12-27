# Mini Island (Windows prototype)

Prototipe Windows sederhana bergaya Poni/Oyenza Studio: "island" kecil di bagian atas layar yang menampilkan jam dan panel cepat (to-do).

## Fitur MVP
- Pill/island selalu di atas (topmost), posisi tengah atas layar.
- Menampilkan jam (update tiap detik) dan tanggal singkat.
- Klik island untuk expand/collapse panel.
- Panel berisi info tanggal/status baterai (best-effort) dan to-do sederhana.
- To-do disimpan lokal ke `island_data.json` (di folder yang sama dengan script).
- Tekan `Esc` untuk keluar.

## Cara menjalankan
Karena ini prototipe Python + Tkinter (biasanya sudah ada di instalasi Python Windows):

```powershell
python C:\Users\fdaab\island-win\island.py
```

## Catatan
- Ini MVP/prototipe, bukan pengganti Poni penuh.
- Pengembangan berikutnya yang natural:
  - kontrol media (SMTC Windows / Now Playing),
  - notifikasi,
  - timer/pomodoro,
  - drag/drop shelf,
  - integrasi dengan app Android (Sambung HP) lewat WebSocket lokal.
