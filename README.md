# 🌙 Luna AI — Personal Voice Assistant with 3D VRM Avatar

> *"Hmph... jangan pikir aku melakukan ini untukmu ya, Tuan."*

Luna adalah asisten suara pribadi berbasis AI lokal yang berjalan sepenuhnya di komputermu — tanpa cloud, tanpa biaya API, tanpa koneksi internet wajib. Luna hadir dalam wujud karakter VRM 3D animasi dengan kepribadian **tsundere** yang menggemaskan, dan mampu mengendalikan berbagai fungsi komputer hanya dengan perintah suara.

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|---|---|
| 🎤 **Voice Recognition** | Input suara real-time menggunakan Web Speech API (Bahasa Indonesia) |
| 🗣️ **Text-to-Speech** | Suara output natural menggunakan Microsoft Edge TTS (`id-ID-GadisNeural`) |
| 🧠 **AI Lokal (Offline)** | Didukung model `qwen2.5:3b` via Ollama — berjalan 100% di perangkat lokal |
| 🎭 **Karakter VRM 3D** | Avatar anime 3D animasi dengan Three.js + `@pixiv/three-vrm` |
| 💤 **Sistem Tidur/Bangun** | Luna mengantuk setelah 30 detik idle, tidur setelah 60 detik — bangun dengan kata "Luna" |
| 👄 **Lip Sync Real-time** | Mulut bergerak sinkron dengan audio menggunakan Web Audio API Analyser |
| 🚀 **Buka Aplikasi** | Perintah suara untuk membuka aplikasi, game, atau website |
| ❌ **Tutup Aplikasi** | Luna bisa mematikan proses yang sedang berjalan |
| ▶️ **Kontrol YouTube** | Jeda, lanjut, ganti video, skip iklan, tutup tab YouTube dengan suara |
| 🎵 **Putar Media** | Cari video/lagu lokal, atau langsung putar dari YouTube |
| 📱 **Kirim WhatsApp** | Kirim pesan WhatsApp via WhatsApp Web dengan animasi ketikan realistis |
| 🔍 **Scan Desktop** | Deteksi otomatis semua shortcut di Desktop untuk membuka aplikasi |

---

## 🏗️ Arsitektur Proyek

```
Luna-AI/
├── server.py              # Backend FastAPI — otak Luna (AI, TTS, automation)
├── desktop_memory.json    # Database shortcut desktop hasil scan
├── static/
│   ├── index.html         # Frontend UI — render VRM, mic, audio player
│   └── *.mp3              # Suara pre-generated (response cepat)
└── models/
    └── Luna/
        └── luna.vrm       # Model karakter 3D Luna (format VRM)
```

---

## ⚙️ Tech Stack

### Backend (`server.py`)
- **[FastAPI](https://fastapi.tiangolo.com/)** — Web framework async untuk API endpoint `/chat`
- **[Ollama](https://ollama.com/)** + `qwen2.5:3b` — Inference LLM lokal (bisa diganti model lain)
- **[edge-tts](https://github.com/rany2/edge-tts)** — Text-to-Speech gratis via Microsoft Neural Voice
- **[pyautogui](https://pyautogui.readthedocs.io/)** — Kontrol keyboard/mouse untuk YouTube & WhatsApp
- **[psutil](https://psutil.readthedocs.io/)** — Manajemen proses untuk fitur "tutup aplikasi"
- **[AppOpener](https://github.com/andrewpaulye/appopener)** — Buka aplikasi lewat nama
- **[pywhatkit](https://github.com/Ankit404butfound/PyWhatKit)** — Utilitas (fallback YouTube)
- **[pygetwindow](https://github.com/asweigart/PyGetWindow)** — Fokus window browser/WhatsApp
- **[pyperclip](https://github.com/asweigart/pyperclip)** — Clipboard untuk ketik karakter non-ASCII di WA

### Frontend (`static/index.html`)
- **[Three.js](https://threejs.org/) r157** — Render 3D scene
- **[@pixiv/three-vrm](https://github.com/pixiv/three-vrm) v2** — Load & animasi karakter VRM
- **Web Speech API** — Speech-to-Text di browser (Chromium)
- **Web Audio API** — Analisis frekuensi audio untuk lip sync

---

## 🚀 Cara Menjalankan

### 1. Prasyarat
- Python 3.10+
- [Ollama](https://ollama.com/download) terinstall dan berjalan
- Google Chrome (untuk fitur PWA & Speech Recognition)

### 2. Install Model AI
```bash
ollama pull qwen2.5:3b
```

### 3. Install Dependensi Python
```bash
pip install fastapi uvicorn edge-tts AppOpener ollama psutil pywhatkit pyautogui pyperclip pygetwindow
```

### 4. Jalankan Server
```bash
python server.py
```

Luna akan otomatis membuka Chrome dalam mode aplikasi (PWA) dan siap menerima perintah suaramu!

---

## 🎮 Cara Pakai

Setelah Luna online, cukup ucapkan perintahmu dalam **Bahasa Indonesia**:

| Perintah Contoh | Hasil |
|---|---|
| *"Luna, buka Discord"* | Membuka Discord dari Desktop |
| *"Luna, putar lagu Ado"* | Memutar lagu Ado di YouTube |
| *"Luna, jeda videonya"* | Menekan pause di YouTube |
| *"Luna, kirim pesan ke Mama bilang sudah makan"* | Kirim WA ke kontak Mama |
| *"Luna, tutup Chrome"* | Menutup proses Chrome |
| *"Luna, siapa penemu listrik?"* | Menjawab pertanyaan umum via AI |
| *"Luna, kamu boleh tidur"* | Luna masuk mode tidur |

---

## ⚠️ Keterbatasan

- Speech Recognition membutuhkan browser Chromium (Chrome/Edge)
- Kontrol YouTube bergantung pada window browser yang aktif
- Pengiriman WhatsApp memerlukan WhatsApp Web sudah login
- Model `qwen2.5:3b` berjalan optimal dengan GPU minimal GTX 1650 Super + 8GB VRAM/RAM
- File model `.vrm` Luna tidak disertakan dalam repositori (perlu disiapkan sendiri)

---

## 🙏 Credits

Dibuat dengan ❤️ oleh **Rafiq Ande Rama** ([@RAR27DEV](https://github.com/RAR27DEV))

Terinspirasi dari konsep AI Companion lokal yang berjalan tanpa bergantung pada cloud berbayar.

---

> *Hardware yang digunakan selama development: PC DDR3 + GTX 1650 Super 4GB VRAM — bukti bahwa AI lokal bisa berjalan di hardware terjangkau!*
