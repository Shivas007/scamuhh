
import json
import sqlite3
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from transformers import pipeline

# Load SMS model (pretrained)
try:
    nlp_model = pipeline("text-classification", model="mrm8488/bert-tiny-finetuned-sms-spam-detection")
    use_ai_model = True
except Exception:
    use_ai_model = False

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Load phone blacklist
with open("spam_numbers.json") as f:
    spam_numbers = json.load(f)

# DB setup
def init_db():
    conn = sqlite3.connect("logs.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  input TEXT, type TEXT, result TEXT, reason TEXT)""")
    conn.commit()
    conn.close()

init_db()

def log_result(user_input, input_type, result, reason):
    conn = sqlite3.connect("logs.db")
    c = conn.cursor()
    c.execute("INSERT INTO logs (input, type, result, reason) VALUES (?, ?, ?, ?)", 
              (user_input, input_type, result, reason))
    conn.commit()
    conn.close()

# ---- Detection functions ----
def detect_sms(text):
    if use_ai_model:
        result = nlp_model(text)[0]
        label = "Scam" if result['label'].lower().startswith("spam") else "Legit"
        return label, f"Confidence: {result['score']:.2f}, Reason: AI classification"
    else:
        scam_words = ["win", "prize", "claim", "lottery", "urgent"]
        found = [w for w in scam_words if w in text.lower()]
        if found:
            return "Scam", f"Contains keywords: {', '.join(found)}"
        return "Legit", "No scam keywords found"

def check_phone(number):
    if number in spam_numbers:
        return "Scam", "Blacklisted number"
    if number.startswith("1900") or number.startswith("900"):
        return "Scam", "Premium-rate number"
    return "Legit", "Safe number"

def check_url(url):
    suspicious = ["login", "update", "free", "win", "prize"]
    if any(x in url.lower() for x in suspicious):
        return "Scam", "Contains suspicious words"
    if "paypal" in url.lower() and "paypal.com" not in url.lower():
        return "Scam", f"Suspicious domain: {url}"
    return "Legit", "Safe URL"

# ---- Routes ----
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/detect_sms")
async def detect_sms_route(request: Request, sms: str = Form(...)):
    result, reason = detect_sms(sms)
    log_result(sms, "sms", result, reason)
    return templates.TemplateResponse("index.html", {"request": request, "sms_result": result, "sms_reason": reason})

@app.post("/detect_phone")
async def detect_phone_route(request: Request, phone: str = Form(...)):
    result, reason = check_phone(phone)
    log_result(phone, "phone", result, reason)
    return templates.TemplateResponse("index.html", {"request": request, "phone_result": result, "phone_reason": reason})

@app.post("/detect_url")
async def detect_url_route(request: Request, url: str = Form(...)):
    result, reason = check_url(url)
    log_result(url, "url", result, reason)
    return templates.TemplateResponse("index.html", {"request": request, "url_result": result, "url_reason": reason})

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    conn = sqlite3.connect("logs.db")
    c = conn.cursor()
    c.execute("SELECT type, result, reason FROM logs")
    rows = c.fetchall()
    conn.close()

    scam_count = sum(1 for r in rows if r[1] == "Scam")
    total = len(rows)
    scam_percent = (scam_count/total*100) if total > 0 else 0

    scam_keywords = {}
    scam_domains = {}

    for _, _, reason in rows:
        if "keyword" in reason.lower():
            for word in reason.split(":")[-1].split(","):
                w = word.strip()
                if w:
                    scam_keywords[w] = scam_keywords.get(w, 0) + 1
        if "domain" in reason.lower():
            dom = reason.split(":")[-1].strip()
            scam_domains[dom] = scam_domains.get(dom, 0) + 1

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "scam_percent": scam_percent,
        "scam_keywords": scam_keywords,
        "scam_domains": scam_domains
    })
