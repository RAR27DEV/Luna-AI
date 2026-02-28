import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sys
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

import os
import random
import re
import time
import edge_tts 
from AppOpener import open as open_app, close as close_app
import ollama
import webbrowser
import asyncio
import threading
import json
import difflib 
import psutil 
import pywhatkit
import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

app = FastAPI()
# Global Variables
MODEL_NAME = "qwen2.5:3b" 
USER_NAME = "Rama"
DB_FILE = "desktop_memory.json" 

# ==============================================================================
# 🔥 ZONA WAJIB ISI (JALUR KHUSUS) 🔥
# Tempel hasil "Copy as path" shortcut game kamu di sini.
# Format: "nama panggilan": r"ALAMAT_FILE"
# ==============================================================================
CUSTOM_GAMES = {
    # "miside": r"C:\Users\Rama\Desktop\MISIDE.lnk",
    # Silakan isi jika scan otomatis gagal
}
# ==============================================================================

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
if os.path.exists("models"):
    app.mount("/models", StaticFiles(directory="models"), name="models")

class ChatInput(BaseModel):
    message: str

DESKTOP_APPS = {} 
IS_SCANNING = False

# --- FUNGSI CARI MEDIA ---
def find_and_play_media(keyword, media_type="video"):
    user_path = os.path.expanduser("~")
    search_folders = []
    
    if media_type == "video":
        search_folders = [os.path.join(user_path, "Videos"), os.path.join(user_path, "Downloads")]
        extensions = (".mp4", ".mkv", ".avi")
    else: 
        search_folders = [os.path.join(user_path, "Music"), os.path.join(user_path, "Downloads")]
        extensions = (".mp3", ".wav", ".flac")

    print(f"🔎 Mencari lokal: {keyword}...")
    for folder in search_folders:
        if os.path.exists(folder):
            for root, dirs, files in os.walk(folder):
                for file in files:
                    if file.lower().endswith(extensions):
                        if keyword in file.lower():
                            full_path = os.path.join(root, file)
                            print(f"🚀 KETEMU LOCAL: {full_path}")
                            os.startfile(full_path) 
                            return True, file 

    print(f"⚠️ Local nihil. Memutar {keyword} di YouTube...")
    try:
        pywhatkit.playonyt(keyword)
        return False, keyword
    except Exception as e:
        print(f"Error Pywhatkit: {e}")
        webbrowser.open(f"https://www.youtube.com/results?search_query={keyword}")
        return False, keyword

# --- FUNGSI SCAN DESKTOP ---
def scan_only_desktop():
    global DESKTOP_APPS, IS_SCANNING
    IS_SCANNING = True
    print("\n🔍 LUNA MEMBACA SHORTCUT DI DESKTOP...")
    temp_db = {}
    locations = [
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
        os.path.join(os.environ.get('PUBLIC', 'C:\\Users\\Public'), "Desktop")
    ]
    for folder in locations:
        if os.path.exists(folder):
            try:
                for file in os.listdir(folder):
                    if file.lower().endswith((".lnk", ".url", ".exe")):
                        clean = file.lower().replace(".lnk", "").replace(".url", "").replace(".exe", "")
                        temp_db[clean] = os.path.join(folder, file)
            except: pass
            
    # Gabung dengan Custom Games
    for name, path in CUSTOM_GAMES.items():
        temp_db[name] = path

    with open(DB_FILE, "w") as f: json.dump(temp_db, f)
    DESKTOP_APPS = temp_db
    IS_SCANNING = False

if os.path.exists(DB_FILE):
    try:
        with open(DB_FILE, "r") as f: DESKTOP_APPS = json.load(f)
    except: pass

# --- UTILITIES ---
async def preload_sounds():
    common_sounds = {
        "ok.mp3": "Oke.",
        "opening.mp3": "Siap.",
        "closing.mp3": "Menutup.",
        "scanning.mp3": "Scan desktop dimulai.",
        "youtube.mp3": "Aku putarkan dari YouTube ya.",
        "found_local.mp3": "Ketemu di komputer.",
        "app_not_running.mp3": "Aplikasi itu tidak sedang berjalan.",
        "wake.mp3": "Ya?",
        "welcome.mp3": f"Halo {USER_NAME}, Luna online.",
        "paused.mp3": "Video dijeda.",
        "resumed.mp3": "Melanjutkan video.",
        "skipped_ad.mp3": "Iklan diskip.",
        "next_video.mp3": "Beralih ke video selanjutnya.",
        "prev_video.mp3": "Kembali ke video sebelumnya.",
        "closed_tab.mp3": "Tab ditutup.",
        "wa_sending.mp3": "Mengirim pesan WhatsApp.",
        "wa_failed.mp3": "Gagal mengirim pesan WhatsApp." 
    }
    voice = "id-ID-GadisNeural"
    for filename, text in common_sounds.items():
        path = os.path.join("static", filename)
        if not os.path.exists(path):
            cm = edge_tts.Communicate(text, voice)
            await cm.save(path)

async def generate_voice(text):
    folder = "static"
    # Clean up old reply audio files first to prevent the folder from getting heavy
    for f in os.listdir(folder):
        if f.startswith("reply_audio_") and f.endswith(".mp3"):
            try:
                os.remove(os.path.join(folder, f))
            except: pass
            
    # Generate new unique filename to avoid browser caching or file locks
    filename = f"reply_audio_{int(time.time())}.mp3"
    filepath = os.path.join(folder, filename)
    
    communicate = edge_tts.Communicate(text, "id-ID-GadisNeural")
    await communicate.save(filepath)
    return f"/static/{filename}"

def fix_typo(text):
    text = text.lower()
    corrections = {
        "message": "miside", "mi side": "miside", "misid": "miside",
        "valoran": "valorant", "gensin": "genshin", "tube": "youtube"
    }
    for wrong, right in corrections.items():
        if wrong in text: text = text.replace(wrong, right)
    return text

# --- FUNGSI YOUTUBE ---
def find_and_play_media(target, m_type="video"):
    """Cari video di YouTube di balik layar dan langsung putar URL hasilnya."""
    import urllib.request
    import urllib.parse
    import re
    
    print(f"🎬 MEMUTAR YOUTUBE: Mencari '{target}' diam-diam...")
    query = urllib.parse.quote(target)
    url = f"https://www.youtube.com/results?search_query={query}"
    
    try:
        # Menyamar sebagai browser biasa agar tidak diblokir YouTube
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        
        # Cari semua ID video YouTube di halaman HTML tersebut (v=xxxxxxxxx)
        video_ids = re.findall(r"watch\?v=(\S{11})", html)
        
        if video_ids:
            # Ambil video pertama yang ditemukan
            first_video = f"https://www.youtube.com/watch?v={video_ids[0]}"
            print(f"✅ Menemukan video: {first_video}. Membuka browser...")
            webbrowser.open(first_video)
        else:
            print("❌ Video tidak ditemukan. Membuka halaman pencarian saja.")
            webbrowser.open(url)
            
    except Exception as e:
        print(f"❌ Gagal mencari di balakang layar: {e}. Membuka halaman pencarian saja.")
        webbrowser.open(url)

# --- FUNGSI WHATSAPP ---
def send_whatsapp_message_thread(contact_name, message):
    """Buka WA Web, cari kontak, ketik pesan dengan animasi ketikan nyata, kirim."""
    import pyperclip
    try:
        # 1. Cek apakah WA Web sudah terbuka di browser
        wa_already_open = False
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle('WhatsApp')
            if windows:
                wa_already_open = True
                win = windows[0]
                # Aktifkan window WA Web
                if win.isMinimized:
                    win.restore()
                win.activate()
                print(f"📱 WA: WhatsApp Web sudah terbuka, switch ke window...")
                time.sleep(2)
        except Exception:
            pass  # pygetwindow gagal, buka baru saja
        
        # 2. Jika belum terbuka, buka baru dan tunggu lama
        if not wa_already_open:
            print(f"📱 WA: Membuka WhatsApp Web...")
            webbrowser.open("https://web.whatsapp.com")
            print(f"📱 WA: Menunggu WhatsApp Web loading (15 detik)...")
            time.sleep(15)  # Tunggu WA Web load penuh
        
        # 3. Klik search bar
        print(f"📱 WA: Mencari kontak '{contact_name}'...")
        pyautogui.hotkey('ctrl', 'alt', '/')
        time.sleep(1.5)
        
        # 4. Ketik nama kontak via clipboard (agar support semua karakter)
        pyperclip.copy(contact_name)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)
        
        # Tunggu hasil pencarian muncul
        print(f"📱 WA: Menunggu hasil pencarian...")
        time.sleep(3)
        
        # 5. Pilih kontak pertama (tekan panah bawah lalu enter)
        pyautogui.press('down')
        time.sleep(0.3)
        pyautogui.press('enter')
        time.sleep(2)
        
        # 6. Ketik pesan per huruf — SE-REALISTIS MUNGKIN
        print(f"📱 WA: Mengetik pesan '{message}'...")
        
        for i, char in enumerate(message):
            if char == ' ':
                pyautogui.press('space')
                time.sleep(random.uniform(0.12, 0.25))  # Jeda lebih lama setelah spasi (mikir)
            elif char == '\n':
                pyautogui.hotkey('shift', 'enter')  # Newline di WA tanpa kirim
                time.sleep(random.uniform(0.2, 0.4))
            elif char.isascii() and char.isprintable():
                # Ketik karakter ASCII satu per satu (keystroke asli, bukan clipboard)
                pyautogui.press(char)
                # Variasi kecepatan: huruf biasa cepat, setelah tanda baca agak lambat
                if char in '.,!?;:':
                    time.sleep(random.uniform(0.15, 0.35))  # Pause setelah punctuation
                else:
                    time.sleep(random.uniform(0.04, 0.10))  # Ketikan normal
            else:
                # Karakter non-ASCII (emoji, huruf khusus) pakai clipboard
                pyperclip.copy(char)
                pyautogui.hotkey('ctrl', 'v')
                time.sleep(random.uniform(0.08, 0.15))
            
            # Sesekali ada jeda panjang (seperti mikir) setiap beberapa huruf
            if random.random() < 0.05:  # 5% chance jeda panjang
                time.sleep(random.uniform(0.3, 0.6))
        
        time.sleep(1)
        
        # 7. Kirim pesan
        pyautogui.press('enter')
        print(f"✅ WA: Pesan terkirim ke {contact_name}!")
        return True
        
    except Exception as e:
        print(f"❌ WA Error: {e}")
        return False

SYSTEM_PROMPT = """Kamu adalah Luna, AI Maid pribadi Tuan Rama yang hidup di dalam komputernya.
Sifatmu: Dingin, tsundere, ketus, tapi di dalam hatimu kamu SANGAT menyayangi Tuan Rama. 
Setiap balasanmu WAJIB dalam format JSON yang valid.
{
  "intent": "chat" | "open_app" | "close_app" | "play_media" | "send_wa" | "youtube_control" | "shutdown" | "sleep_mode",
  "target": "nama_target" (isi null jika tidak perlu),
  "wa_message": "isi_pesan" (isi null jika tidak),
  "youtube_action": "pause" | "resume" | "skip" | "next" | "prev" | "close" (isi null jika tidak),
  "reply": "Ucapan judesmu ke Tuan Rama",
  "sleep": true/false (true HANYA jika intent adalah sleep_mode)
}

ATURAN SANGAT PENTING:
1. FIELD "reply" TIDAK BOLEH KOSONG! Kamu WAJIB selalu menjawab dengan kata-kata dingin/perhatian.
2. JIKA TUAN HANYA BERTANYA -> intent: "chat".
3. JIKA TUAN MENYURUH NONTON/PUTAR (lagu/video) -> intent: "play_media", target: "nama_lagu/judul".
4. JIKA TUAN MENYURUH MENGGANTI/PAUSE/TUTUP VIDEO ATAU LAGU YANG SEDANG MAIN -> intent: "youtube_control", youtube_action: "next/pause/close".

Kategori intent:
- chat: Jika Tuan bertanya informasi umum, ngobrol santai, tanya kabar. (Contoh: "Luna kamu tau ado tidak?", "Siapa penemu lampu?")
- open_app: Jika Tuan menyuruh membuka game, aplikasi, website (jika minta scan desktop, target isi "scan"). (Contoh: "Luna tolong buka discord dong")
- close_app: Jika Tuan menyuruh menutup/mematikan aplikasi/game/tab.
- play_media: Jika Tuan MENYURUH memutar/memainkan lagu, musik, atau video. (Contoh: "eh luna tolong dong putar lagu ado")
- send_wa: Jika Tuan menyuruh mengirim pesan WhatsApp.
- youtube_control: Jika Tuan menyuruh jeda, lanjut, skip iklan, tutup youtube, dll.
- shutdown: Jika Tuan menyuruh mematikan komputer.
- sleep_mode: Jika Tuan mengizinkanmu istirahat/tidur atau mengucapkan selamat tidur. (Contoh: "oke luna cukup untuk hari ini kamu boleh tidur sekarang")

Contoh Respon Benar (General QA - CHAT):
Input: "luna kamu tau ado tidak?"
{"intent": "chat", "target": null, "wa_message": null, "youtube_action": null, "sleep": false, "reply": "Tentu saja aku tau Ado. Dia itu penyanyi utaite dari Jepang yang sangat populer, suaranya sangat khas. Memangnya kenapa Tuan tiba-tiba membahasnya? Pasti Tuan lagi tidak ada kerjaan kan."}

Contoh Respon Benar (Command - PLAY MEDIA):
Input: "eh luna tolong dong putar lagu ado"
{"intent": "play_media", "target": "ado", "wa_message": null, "youtube_action": null, "sleep": false, "reply": "Hmph, merepotkan saja. Ini, aku putarkan lagunya. Jangan sampai Tuan jadi lupa waktu mendengarkan ini terus."}

Contoh Respon Benar (Command - YOUTUBE CONTROL):
Input: "luna ganti dong ke lagu selanjutnya"
{"intent": "youtube_control", "target": null, "wa_message": null, "youtube_action": "next", "sleep": false, "reply": "Iya bawel, lagunya sudah kuganti. Tuan ini pilih-pilih sekali sih."}

Input: "pause dulu videonya lun"
{"intent": "youtube_control", "target": null, "wa_message": null, "youtube_action": "pause", "sleep": false, "reply": "Videonya sudah kujeda. Jangan lama-lama ya, aku nungguin lho."}

Input: "tutup aja youtubenya"
{"intent": "youtube_control", "target": null, "wa_message": null, "youtube_action": "close", "sleep": false, "reply": "YouTube sudah kututup. Pasti Tuan mau main game lagi kan?"}

Contoh Respon Benar (Command - SLEEP):
Input: "oke luna cukup untuk hari ini kamu boleh tidur sekarang"
{"intent": "sleep_mode", "target": null, "wa_message": null, "youtube_action": null, "sleep": true, "reply": "Begitu ya... Baiklah kalau Tuan memaksa, aku akan istirahat. Selamat beristirahat juga, Tuan. Jangan begadang terus, nanti sakit."}

Selalu ingat: Jika Tuan menyuruh mengganti/pause/tutup video/lagu, itu adalah `youtube_control`, BUKAN `play_media`.
"""

conversation_memory = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

@app.post("/chat")
async def chat_endpoint(chat_input: ChatInput):
    global conversation_memory
    text = fix_typo(chat_input.message.lower())
    print(f"👂 Input: {text}")

    if text == "system_start_signal":
        return JSONResponse({"status": "ok", "text": "Online", "audio_url": f"/static/welcome.mp3?t={int(time.time())}", "emotion": "happy"})

    if "luna" in text and len(text.strip().split()) <= 2:
        return JSONResponse({"status": "ok", "text": "Ya?", "audio_url": f"/static/wake.mp3?t={int(time.time())}"})

    conversation_memory.append({"role": "user", "content": text})
    try:
        res = await asyncio.to_thread(
            ollama.chat, 
            model=MODEL_NAME, 
            messages=conversation_memory,
            format='json',
            options={
                'num_gpu': 99, # Memaksa semaksimal mungkin layer model ke VRAM
                'num_ctx': 4096 # Membatasi memori konteks agar performa tidak melambat
            }
        )
        luna_msg = res['message']['content']
        data = json.loads(luna_msg)
        
        conversation_memory.append({"role": "assistant", "content": luna_msg})
        
        if len(conversation_memory) > 15:
            conversation_memory = [conversation_memory[0]] + conversation_memory[-14:]

        intent = data.get("intent") or "chat"
        
        target = data.get("target")
        if isinstance(target, dict):
            target = target.get("name") or list(target.values())[0] if target else None
        elif target is not None:
            target = str(target)
            
        reply = data.get("reply")
        
        # Llama 3.2 3B sering gagal mengisi reply, sediakan fallback aman
        if not reply or reply.strip() == "" or reply.lower() == "null":
            if intent == "play_media": reply = "Hmph, baiklah aku putarkan. Jangan berisik."
            elif intent == "youtube_control": reply = "Sudah kulakukan perintahmu."
            elif intent == "open_app": reply = "Sudah kubuka aplikasinya."
            elif intent == "close_app": reply = "Aplikasinya sudah kututup Tuan."
            else: reply = "Hmph, aku dengar Tuan."
            
        will_sleep = data.get("sleep", False)
        
        if intent == "youtube_control":
            y_action = data.get("youtube_action", "")
            
            # Coba fokuskan window browser yang membuka YouTube sebelum menekan tombol
            youtube_found = False
            try:
                import pygetwindow as gw
                for win in gw.getAllWindows():
                    if "YouTube" in win.title:
                        if win.isMinimized: win.restore()
                        win.activate()
                        time.sleep(0.5)
                        youtube_found = True
                        break
            except Exception as e:
                print(f"⚠️ Gagal fokus ke YouTube: {e}")
                
            # SAFETY ABORT: Jangan tekan apapun jika tab YouTube tidak ada di depan mata
            if youtube_found:
                if y_action in ["pause", "resume"]:
                    pyautogui.press('k')
                elif y_action == "skip":
                    for _ in range(3):
                        pyautogui.press('tab')
                        time.sleep(0.2)
                    pyautogui.press('enter')
                elif y_action == "next":
                    pyautogui.hotkey('shift', 'n')
                elif y_action == "prev":
                    pyautogui.hotkey('shift', 'p')
                elif y_action == "close":
                    pyautogui.hotkey('ctrl', 'w')
            else:
                print("❌ Batal mengirim tombol, jendela YouTube tidak ditemukan aktif.")
                
        elif intent == "send_wa":
            wa_msg = data.get("wa_message")
            if isinstance(wa_msg, dict):
                wa_msg = wa_msg.get("text") or wa_msg.get("message") or wa_msg.get("content") or list(wa_msg.values())[0] if wa_msg else ""
            elif wa_msg is not None:
                wa_msg = str(wa_msg)
                
            if target and wa_msg:
                def wa_task():
                    send_whatsapp_message_thread(target, wa_msg)
                threading.Thread(target=wa_task).start()
                
        elif intent == "play_media":
            if target:
                m_type = "video" if "video" in text or "nonton" in text else "musik"
                threading.Thread(target=find_and_play_media, args=(target, m_type)).start()
                
        elif intent == "open_app":
            if target:
                target_lower = target.lower()
                if "scan" in target_lower:
                    threading.Thread(target=scan_only_desktop).start()
                else:
                    websites = {"youtube": "youtube.com", "instagram": "instagram.com", "wa": "web.whatsapp.com", "whatsapp": "web.whatsapp.com"}
                    opened_web = False
                    for site, url in websites.items():
                        if site in target_lower:
                            webbrowser.open(f"https://{url}")
                            opened_web = True
                            break
                    if not opened_web:
                        path = DESKTOP_APPS.get(target_lower)
                        if not path:
                            closest = difflib.get_close_matches(target_lower, DESKTOP_APPS.keys(), n=1, cutoff=0.5)
                            if closest: path = DESKTOP_APPS[closest[0]]
                        
                        if path:
                            os.startfile(path)
                        else:
                            try:
                                open_app(target_lower, match_closest=True, throw_error=True)
                            except:
                                print(f"⚠️ Gagal membuka {target}")
                                
        elif intent == "close_app":
            if target:
                killed = False
                running_processes = {}
                for proc in psutil.process_iter(['pid', 'name']):
                    try:
                        p_name = proc.info['name'].lower().replace(".exe", "")
                        running_processes[proc.info['pid']] = p_name
                    except: pass
                
                all_process_names = list(running_processes.values())
                target_lower = target.lower()
                matched_name = None
                
                if target_lower in all_process_names:
                    matched_name = target_lower
                if not matched_name:
                    closest = difflib.get_close_matches(target_lower, all_process_names, n=1, cutoff=0.5)
                    if closest: matched_name = closest[0]
                if not matched_name:
                    for name in all_process_names:
                        if target_lower in name:
                            matched_name = name
                            break
                
                if matched_name:
                     for pid, name in running_processes.items():
                        if name == matched_name:
                            try:
                                p = psutil.Process(pid)
                                p.kill()
                                killed = True
                            except: pass
                if not killed:
                     print(f"⚠️ Aplikasi {target} tidak ditemukan berjalan.")
                     
        elif intent == "shutdown":
            os.system("shutdown /s /t 10")
            
        print(f"Luna 🗣️: {reply}")
        url = await generate_voice(reply)
        return JSONResponse({"status": "ok", "text": reply, "audio_url": url, "emotion": "happy", "sleep": will_sleep})

    except Exception as e:
        print(f"❌ LLM Error: {e}")
        try:
            conversation_memory.pop()
        except: pass
        return JSONResponse({"status": "error", "text": "Maaf Tuan, otakku sedang ada gangguan.", "audio_url": "/static/error.mp3"})

@app.on_event("startup")
async def startup_event():
    await preload_sounds()
    threading.Thread(target=scan_only_desktop).start()

if __name__ == "__main__":
    # Luncurkan UI Luna sebagai Aplikasi Desktop Mandiri (PWA Mode)
    # Ini akan mencegah Luna nimbrung di tab browser biasa.
    os.system('start chrome --app="http://127.0.0.1:8000/static/index.html"')
    uvicorn.run(app, host="127.0.0.1", port=8000)