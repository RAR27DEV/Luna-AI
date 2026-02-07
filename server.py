import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import random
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

app = FastAPI()
MODEL_NAME = "gemma:2b" 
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
        "welcome.mp3": f"Halo {USER_NAME}, Luna online." 
    }
    voice = "id-ID-GadisNeural"
    for filename, text in common_sounds.items():
        path = os.path.join("static", filename)
        if not os.path.exists(path):
            cm = edge_tts.Communicate(text, voice)
            await cm.save(path)

async def generate_voice(text, filename):
    folder = "static"
    filepath = os.path.join(folder, filename)
    for file in os.listdir(folder):
        if file.endswith(".mp3") and "reply_" in file and file != filename:
            try: os.remove(os.path.join(folder, file))
            except: pass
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

@app.post("/chat")
async def chat_endpoint(chat_input: ChatInput):
    text = fix_typo(chat_input.message.lower())
    print(f"👂 Input: {text}")

    if text == "system_start_signal":
        return JSONResponse({"status": "ok", "text": "Online", "audio_url": "/static/welcome.mp3", "emotion": "happy"})

    # --- MEDIA PLAYER ---
    if "video" in text or "musik" in text or "lagu" in text or "putar" in text or "nonton" in text:
        m_type = "video" if "video" in text or "nonton" in text else "musik"
        clean_query = text.replace("buka", "").replace("putar", "").replace("nonton", "").replace("dengar", "").replace("video", "").replace("musik", "").replace("lagu", "").replace("luna", "").strip()
        
        if clean_query:
            found, result_name = find_and_play_media(clean_query, m_type)
            if found:
                return JSONResponse({"status": "ok", "text": f"Memutar {result_name}", "audio_url": "/static/found_local.mp3", "emotion": "happy"})
            else:
                return JSONResponse({"status": "ok", "text": f"Memutar {clean_query} di YouTube", "audio_url": "/static/youtube.mp3", "emotion": "happy"})

    # --- BUKA APLIKASI ---
    if "buka" in text:
        if "scan" in text:
            t = threading.Thread(target=scan_only_desktop)
            t.start()
            return JSONResponse({"status": "ok", "text": "Scanning...", "audio_url": "/static/scanning.mp3"})

        websites = {"youtube": "youtube.com", "instagram": "instagram.com", "wa": "web.whatsapp.com"}
        for site, url in websites.items():
            if site in text:
                webbrowser.open(f"https://{url}")
                return JSONResponse({"status": "ok", "text": f"Buka {site}", "audio_url": "/static/opening.mp3"})
        
        target = text.split("buka", 1)[1].strip().replace("luna", "").strip().replace(" ", "")
        if target:
            path = DESKTOP_APPS.get(target)
            if not path:
                closest = difflib.get_close_matches(target, DESKTOP_APPS.keys(), n=1, cutoff=0.5)
                if closest: path = DESKTOP_APPS[closest[0]]
            
            if path:
                os.startfile(path)
                return JSONResponse({"status": "ok", "text": "Membuka.", "audio_url": "/static/opening.mp3", "emotion": "happy"})
            
            try:
                open_app(target, match_closest=True, throw_error=True)
                return JSONResponse({"status": "ok", "text": "Membuka.", "audio_url": "/static/opening.mp3"})
            except:
                return JSONResponse({"status": "ok", "text": "Gagal.", "audio_url": "/static/not_found.mp3"})

    # --- TUTUP APLIKASI (SMART KILL / FUZZY MATCH) ---
    elif "tutup" in text:
        target = text.split("tutup", 1)[1].strip().replace("luna", "").strip()
        print(f"🔪 Target Kill: {target}")
        
        killed = False
        
        # 1. Ambil SEMUA nama process yang sedang jalan
        running_processes = {} # map: nama -> pid
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                # Bersihkan nama (.exe) dan lowercase
                p_name = proc.info['name'].lower().replace(".exe", "")
                running_processes[proc.info['pid']] = p_name
            except: pass
        
        all_process_names = list(running_processes.values())
        
        # 2. Cari yang MIRIP dengan target (Fuzzy Match)
        # Target: "misidee" -> Match: "miside" (atau shipping-miside, dll)
        
        # A. Cek Exact Match (Persis)
        matched_name = None
        if target in all_process_names:
            matched_name = target
        
        # B. Cek Close Match (Mirip-mirip / Typo)
        if not matched_name:
            closest = difflib.get_close_matches(target, all_process_names, n=1, cutoff=0.5)
            if closest:
                matched_name = closest[0]
                print(f"✨ Smart Kill: '{target}' dianggap '{matched_name}'")

        # C. Cek Partial Match (Mengandung kata)
        if not matched_name:
            for name in all_process_names:
                if target in name:
                    matched_name = name
                    print(f"✨ Partial Kill: '{target}' ditemukan di dalam '{name}'")
                    break
        
        # 3. Eksekusi Matikan
        if matched_name:
            for pid, name in running_processes.items():
                if name == matched_name:
                    try:
                        p = psutil.Process(pid)
                        p.kill() # DIE!
                        killed = True
                        print(f"   -> Mematikan PID {pid}: {name}")
                    except: pass
        
        if killed:
            return JSONResponse({"status": "ok", "text": f"Menutup {target}", "audio_url": "/static/closing.mp3"})
        else:
            return JSONResponse({"status": "ok", "text": "Aplikasi tidak ditemukan berjalan.", "audio_url": "/static/app_not_running.mp3", "emotion": "sad"})

    elif "matikan komputer" in text:
        os.system("shutdown /s /t 10")
        return JSONResponse({"status": "ok", "text": "Bye", "audio_url": "/static/shutdown.mp3"})

    if "luna" in text:
        if len(text.strip().split()) <= 2:
            return JSONResponse({"status": "ok", "text": "Ya?", "audio_url": "/static/wake.mp3"})
        try:
            prompt = f"Jawab singkat: {text.replace('luna', '')}"
            res = await asyncio.to_thread(ollama.chat, model=MODEL_NAME, messages=[{'role': 'user', 'content': prompt}])
            reply = res['message']['content']
            fname = f"reply_{random.randint(100,999)}.mp3"
            url = await generate_voice(reply, fname)
            return JSONResponse({"status": "ok", "text": reply, "audio_url": url, "emotion": "happy"})
        except: return JSONResponse({"status": "error", "text": "Error", "audio_url": "/static/error.mp3"})

    return JSONResponse({"status": "ignored"})

@app.on_event("startup")
async def startup_event():
    await preload_sounds()
    threading.Thread(target=scan_only_desktop).start()

if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:8000/static/index.html")
    uvicorn.run(app, host="127.0.0.1", port=8000)