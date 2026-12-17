# 🐍 sss-nack — Edisi Cozy Minimalist (`GAME_UAS_PBO`)

**sss-nack** adalah permainan *Snake* 2D berbasis Python dan `pygame` dengan tema visual *Cozy Minimalist*. Proyek ini dikembangkan sebagai tugas **Ujian Akhir Semester (UAS)** mata kuliah **Pemrograman Berorientasi Objek**, Program Studi D4 Manajemen Informatika, Fakultas Vokasi, **Universitas Negeri Surabaya (UNESA)** tahun 2026

---

## 👥 Tim Pengembang (Kelompok 6)

| No | Nama Lengkap | NIM | Program Studi |
| :-: | :--- | :---: | :--- |
| 1 | **Farahdiba' Indirasanti Saputra** | `25091397008` | D4 Manajemen Informatika |
| 2 | **Nilam Sekar Ayu** | `25091397024` | D4 Manajemen Informatika |
| 3 | **Lingga Fadhillah Daniswara** | `25091397028` | D4 Manajemen Informatika |
---

## ✨ Fitur Utama
* **3 Mode Permainan:**
  * **Santai** — Tembus dinding (kecepatan dasar: 7)
  * **Klasik** — Dinding batas, mode *default* (kecepatan dasar: 8)
  * **Ngebut** — Dinding batas dengan kecepatan awal lebih tinggi (kecepatan dasar: 11)
* **3 Jenis Makanan:**
  * 🍎 **Apel** — Panjang `+1`, Skor `+10` (tanpa batas waktu)
  * ⚡ **Petir** — Kecepatan `1,6x` selama 5 detik, Skor `+25` (masa berlaku 8 detik)
  * ☠️ **Racun** — Panjang `-2`, Skor `-15` (masa berlaku 10 detik)
* **3 Tema Visual:** *Matcha Cream*, *Misty Sky*, dan *Cozy Dusk*.
* **Efek Suara & Musik:** Audio prosedural yang dapat dinyalakan atau dimatikan.
* **Papan Skor (Leaderboard):** Menyimpan 5 skor tertinggi per mode secara otomatis di `snake_leaderboard.json`.
* **Statistik & Efek Visual:** Menampilkan statistik makanan di layar *Permainan Selesai*, partikel saat makanan dimakan, dan teks skor melayang

---

## 🎮 Kontrol Permainan

| Tombol | Fungsi |
| :--- | :--- |
| `Panah` / `W, A, S, D` | Menggerakkan ular (di menu: pilih mode) |
| `Enter` / `Spasi` | Memulai permainan dari menu |
| `P` / `Esc` | Menjeda dan melanjutkan permainan |
| `R` | Main lagi setelah *Permainan Selesai* |
| `M` | Kembali ke menu utama |
| `T` | Mengganti tema visual |
| `B` | Menyalakan / mematikan musik latar |
| `N` | Menyalakan / mematikan efek suara |
| `Klik Kiri Mouse` | Memilih mode dan menekan tombol *Mulai Bermain* |
---

## 📁 Struktur Direktori

```text
GAME_UAS_PBO/
├── audio/
│   ├── musik_latar_snake_evolved.wav
│   ├── sfx_game_over.wav
│   ├── sfx_makan_apel.wav
│   ├── sfx_petir_speed.wav
│   └── sfx_racun.wav
├── elemen/
│   ├── apel.png
│   ├── badan_ular.png
│   ├── badan_ular_selang.png
│   ├── kepala_ular.png
│   ├── petir.png
│   └── racun.png
├── .gitignore
├── README.md
├── requirements.txt
├── snake_leaderboard.json
└── sss_nack.py
