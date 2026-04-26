import os
import time

import requests
from fastapi import FastAPI, HTTPException, Header

app = FastAPI()

TELEGRAM_TOKEN=os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID=os.getenv("TELEGRAM_CHAT_ID")
TIME_ALARM=os.getenv("TIME_ALARM")
CORRECT_PASSWORD=os.getenv("CORRECT_PASSWORD")
API_KEY=os.getenv("API_KEY")

current_alarm = {}


def check_api_key(x_api_key: str):
    if x_api_key != API_KEY:
        raise HTTPException(403, "Forbidden")


def send_message(text: str):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return

    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
        json={"chat_id": TELEGRAM_CHAT_ID, "text": text}
    )

@app.post("/start-alarm")
def start_current_alarm(x_api_key: str = Header(None)):
    check_api_key(x_api_key)

    global current_alarm
    if current_alarm:
        raise HTTPException(409, "Alarm is busy")

    current_alarm = {
        "status": "pending",
        "expires_at": time.time() + int(TIME_ALARM)
    }
    send_message("🚨 Warning! Enter password:")
    return {"ok": True}


@app.get("/alarm-status")
def alarm_status(x_api_key: str = Header(None)):
    check_api_key(x_api_key)

    global current_alarm
    if not current_alarm:
        raise HTTPException(404, "No current alarm")

    if time.time() > current_alarm["expires_at"]:
        current_alarm["status"] = "bad"

    return {"status": current_alarm["status"]}


@app.post("/submit-password")
def submit_password(password: str, x_api_key: str = Header(None)):
    check_api_key(x_api_key)

    global current_alarm
    if not current_alarm:
        raise HTTPException(404, "No current alarm")

    if time.time() > current_alarm["expires_at"]:
        current_alarm["status"] = "bad"
        current_alarm.clear()
        return {"status": "expired"}

    if password == CORRECT_PASSWORD:
        current_alarm["status"] = "disarm"
    else:
        current_alarm["status"] = "bad"

    status = current_alarm["status"]
    current_alarm.clear()
    return {"status": status}
