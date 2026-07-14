import requests
import json
import time
import threading
import os
from http.server import HTTPServer, BaseHTTPRequestHandler

AI_API_KEY = "sk-B56u9PbH8TMlJTd8eJqlUD7TIG9o0oV8tlcEZKig2Eq9duBW" 
AI_URL = "https://api.gapgpt.app/v1/chat/completions"

TOKENS = [
    "1259089716:LUlKgHHfs8fAgk4KEkDEj4KOAiATIdMCx0I",
    "1766837022:UKMhkAfTRaSC54UcvYlVD-jLv_Idg_p5K1g"
]

OFFICE_NAME = "⚖️ دفتر وکالت اکبر کلانتری ⚖️"
ADMIN_USERNAMES = ["Edalat_khahan_nikomanesh"] 
LOGO_URL = "https://data.1024tera.com/thumbnail/76cb21b60b101a13fc993ebbfd0c77ed" 
LAT, LON = 35.69704164675403, 51.25442710834557

admin_ids = set()

class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bale Bot is running healthy!")

def start_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), DummyHandler)
    server.serve_forever()

def get_ai_response(user_text):
    try:
        payload = {
            "model": "gpt-4o", 
            "messages": [
                {"role": "system", "content": f"شما یک دستیار حقوقی ارشد و بسیار مودب برای {OFFICE_NAME} هستید. پاسخ‌ها را کوتاه، حرفه‌ای و کاربردی بنویسید."},
                {"role": "user", "content": user_text}
            ],
            "temperature": 0.7
        }
        headers = {'Authorization': f'Bearer {AI_API_KEY}', 'Content-Type': 'application/json'}
        response = requests.post(AI_URL, json=payload, headers=headers, timeout=15)
        return response.json()['choices'][0]['message']['content']
    except: return "سیستم مشاوره هوشمند در دسترس نیست."

def call_bale_api(token, method, params=None):
    try:
        url = f"https://tapi.bale.ai/bot{token}/{method}"
        res = requests.post(url, json=params, timeout=20) if method != "getUpdates" else requests.get(url, params=params, timeout=20)
        return res.json() if res.status_code == 200 else None
    except: return None

def run_bot_worker(token):
    global admin_ids
    offset = 0
    kb = {"keyboard": [[{"text": "🤖 مشاوره هوشمند (AI)"}], [{"text": "🟢 درخواست تماس فوری", "request_contact": True}], [{"text": "🔵 ارسال مدارک پرونده"}, {"text": "🟡 پیگیری وضعیت"}], [{"text": "📞 تلفن و ساعت کاری"}, {"text": "🏢 آدرس دفتر"}, {"text": "📍 نقشه (لوکیشن)"}]], "resize_keyboard": True}
    while True:
        try:
            updates = call_bale_api(token, "getUpdates", {"offset": offset, "timeout": 10})
            if updates and updates.get("ok"):
                for up in updates["result"]:

                    offset = up["update_id"] + 1
                    if "message" not in up: continue
                    msg = up["message"]
                    cid = msg["chat"]["id"]
                    fname = msg["from"].get("first_name", "کاربر")
                    if msg["from"].get("username", "") in ADMIN_USERNAMES: admin_ids.add(cid)
                    if "contact" in msg:
                        for aid in admin_ids: call_bale_api(token, "sendMessage", {"chat_id": aid, "text": f"🚨 درخواست تماس\n👤 {fname}\n📞 {msg['contact']['phone_number']}"})
                        call_bale_api(token, "sendMessage", {"chat_id": cid, "text": "✅ دریافت شد.", "reply_markup": kb})
                    elif "text" in msg:
                        txt = msg["text"]
                        if txt == "/start":
                            call_bale_api(token, "sendPhoto", {"chat_id": cid, "photo": LOGO_URL, "caption": f"✨ سلام {fname}\nبه {OFFICE_NAME} خوش آمدید."})
                            call_bale_api(token, "sendMessage", {"chat_id": cid, "text": "گزینه را انتخاب کنید:", "reply_markup": kb})
                        elif txt == "📞 تلفن و ساعت کاری":
                            call_bale_api(token, "sendMessage", {"chat_id": cid, "text": "⏳ ۱۷ الی ۲۰\n☎️ 02144526484", "replymarkup": kb})
                        elif txt == "🏢 آدرس دفتر":
                            call_bale_api(token, "sendMessage", {"chat_id": cid, "text": "🏢 تهران، تهرانسر، بلوار اصلی، پلاک ۱۲", "reply_markup": kb})
                        else:
                            ai_ans = get_ai_response(txt)
                            call_bale_api(token, "sendMessage", {"chat_id": cid, "text": f"🤖 پاسخ:\n\n{ai_ans}", "reply_markup": kb})
            time.sleep(1)
        except: time.sleep(5)

if _name == "__main__":
    threading.Thread(target=start_dummy_server, daemon=True).start()
    for t in TOKENS: threading.Thread(target=run_bot_worker, args=(t,), daemon=True).start()
    while True: time.sleep(60)
