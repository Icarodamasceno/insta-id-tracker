import json, os, sys, time, random
import urllib.request, urllib.parse, urllib.error

FILE = "watch.json"
TG_TOKEN = os.environ.get("TG_TOKEN")
TG_CHAT = os.environ.get("TG_CHAT")

def fetch(username):
    url = ("https://i.instagram.com/api/v1/users/web_profile_info/?username="
           + urllib.parse.quote(username))
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Linux; Android 13)",
        "x-ig-app-id": "936619743392459",
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.load(r)["data"]["user"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        sys.exit(f"Erro {e.code}: bloqueio/rate limit. Tente mais tarde.")

def load():
    return json.load(open(FILE)) if os.path.exists(FILE) else {}

def save(db):
    json.dump(db, open(FILE, "w"), indent=2, ensure_ascii=False)

def notify(msg):
    print(msg)
    if TG_TOKEN and TG_CHAT:
        data = urllib.parse.urlencode({"chat_id": TG_CHAT, "text": msg}).encode()
        urllib.request.urlopen(
            f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", data, timeout=15)

def snap(u):
    return {"username": u["username"], "name": u["full_name"],
            "bio": u["biography"], "followers": u["edge_followed_by"]["count"]}

def add(username):
    u = fetch(username)
    if not u:
        sys.exit("Perfil não encontrado.")
    db = load()
    db[u["id"]] = snap(u)
    save(db)
    print("ID:", u["id"], db[u["id"]])

def check():
    db = load()
    for uid, old in list(db.items()):
        u = fetch(old["username"])
        if not u or u["id"] != uid:
            notify(f"⚠️ @{old['username']} (ID {uid}) não aponta mais pro mesmo perfil: "
                   "trocou de @, foi apagado ou o @ foi pego por outra pessoa.")
        else:
            new = snap(u)
            for k in ("name", "bio", "followers"):
                if new[k] != old[k]:
                    notify(f"🔔 @{old['username']}: {k} mudou: {old[k]} → {new[k]}")
            db[uid] = new
        time.sleep(random.randint(20, 40))
    save(db)

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "add":
        add(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "check":
        check()
    else:
        print("Uso: python tracker.py add <user> | check")
