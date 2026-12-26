"""Nolasa pabeigto atbilžu skaitu no LimeSurvey un ieraksta to failā data/kopsavilkums.json.

Lietotājvārds un parole tiek ņemti no vides mainīgajiem LIME_USER un LIME_PASSWORD.
"""
import json
import os
import sys
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

API = "https://edmunds-vanags.limesurvey.net/admin/remotecontrol"
SID = 347459
FAILS = "data/kopsavilkums.json"


def rpc(metode, parametri):
    dati = json.dumps({"method": metode, "params": parametri, "id": 1}).encode()
    piepr = urllib.request.Request(API, data=dati, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(piepr, timeout=60) as atb:
        rez = json.load(atb)
    if rez.get("error"):
        sys.exit(f"API kļūda metodē {metode}")
    return rez["result"]


atslega = rpc("get_session_key", [os.environ["LIME_USER"], os.environ["LIME_PASSWORD"]])
if not isinstance(atslega, str):
    sys.exit("Neizdevās pieteikties LimeSurvey API")
try:
    n = rpc("get_summary", [atslega, SID, "completed_responses"])
finally:
    rpc("release_session_key", [atslega])

try:
    n = int(n)
except (TypeError, ValueError):
    sys.exit("API neatgrieza atbilžu skaitu")

with open(FAILS, encoding="utf-8") as f:
    kops = json.load(f)
# Laiks tiek ierakstīts katrā palaišanā, lai lapā būtu redzams pēdējās pārbaudes laiks.
kops["n"] = n
kops["atjaunots"] = datetime.now(ZoneInfo("Europe/Riga")).strftime("%d.%m.%Y %H:%M")
with open(FAILS, "w", encoding="utf-8") as f:
    json.dump(kops, f, ensure_ascii=False)
    f.write("\n")
print("Pabeigtas atbildes:", n)
