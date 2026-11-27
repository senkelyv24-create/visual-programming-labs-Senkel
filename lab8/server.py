# -*- coding: utf-8 -*-
"""Локальная проверка API lab8-senkel-api. Те же пути, что в OpenAPI и в отчёте для Xano.

Запуск из папки lab8: python server.py
Swagger-описание: exports/openapi.yaml, короткая страница: http://127.0.0.1:8088/docs
"""

import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SEED = ROOT / "seed"
HOST = "127.0.0.1"
PORT = 8088
CATEGORIES = {"tent", "sleep", "cook", "light", "pack"}

db = {}
tokens = {}


def load():
    db["clients"] = json.loads((SEED / "clients.json").read_text(encoding="utf-8"))
    db["gear"] = json.loads((SEED / "gear.json").read_text(encoding="utf-8"))
    db["rentals"] = json.loads((SEED / "rentals.json").read_text(encoding="utf-8"))
    db["inspections"] = json.loads((SEED / "inspections.json").read_text(encoding="utf-8"))
    db["users"] = json.loads((SEED / "users.json").read_text(encoding="utf-8"))


def rental_total(days, daily_price):
    """Одна и та же функция для списка прокатов и для сводки по вещи."""
    return round(days * daily_price, 2)


def next_id(rows):
    return max(row["id"] for row in rows) + 1 if rows else 1


def gear_by_id(gear_id):
    for row in db["gear"]:
        if row["id"] == gear_id:
            return row
    return None


def page_args(query):
    try:
        page = max(1, int(query.get("page", ["1"])[0]))
        per_page = min(50, max(1, int(query.get("per_page", ["10"])[0])))
    except ValueError:
        return None
    return page, per_page


def filter_gear(query):
    rows = list(db["gear"])
    category = query.get("category", [""])[0]
    if category:
        if category not in CATEGORIES:
            return None
        rows = [row for row in rows if row["category"] == category]
    available = query.get("available", [""])[0]
    if available == "true":
        rows = [row for row in rows if row["available"]]
    elif available == "false":
        rows = [row for row in rows if not row["available"]]
    sort = query.get("sort", ["id"])[0]
    reverse = sort.startswith("-")
    key = sort[1:] if reverse else sort
    if key not in {"id", "title", "daily_price", "weight_g"}:
        return None
    rows.sort(key=lambda row: row[key], reverse=reverse)
    return rows


def summary(gear):
    related = [row for row in db["rentals"] if row["gear_id"] == gear["id"]]
    checks = [row for row in db["inspections"] if row["gear_id"] == gear["id"]]
    last = max(checks, key=lambda row: row["checked_at"]) if checks else None
    return {
        "gear_id": gear["id"],
        "title": gear["title"],
        "rentals": len(related),
        "days_out": sum(row["days"] for row in related),
        "revenue": round(sum(rental_total(row["days"], gear["daily_price"]) for row in related), 2),
        "last_inspection": last,
    }


def weather(city):
    query_name = "Гродно" if city.strip().lower() in {"grodno", "hrodna", "гродно"} else city
    geo_url = "https://geocoding-api.open-meteo.com/v1/search?" + urlencode(
        {"name": query_name, "count": 8, "language": "ru"}
    )
    with urlopen(geo_url, timeout=15) as response:
        geo = json.loads(response.read().decode("utf-8"))
    results = geo.get("results") or []
    place = None
    for item in results:
        if item.get("country") in {"Беларусь", "Belarus"}:
            place = item
            break
    if place is None and results:
        place = results[0]
    if place is None:
        return None
    forecast_url = "https://api.open-meteo.com/v1/forecast?" + urlencode(
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m",
        }
    )
    with urlopen(forecast_url, timeout=15) as response:
        forecast = json.loads(response.read().decode("utf-8"))
    return {
        "city": place.get("name") or city,
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "temperature_c": forecast["current"]["temperature_2m"],
        "source": "open-meteo",
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("%s %s" % (self.address_string(), fmt % args))

    def send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def user_from_token(self):
        header = self.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return None
        return tokens.get(header[7:].strip())

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)
        if path == "/":
            self.send_json(200, {"status": "ok", "data": {"workspace": "lab8-senkel-api", "surname": "Senkel"}})
            return
        if path == "/docs":
            self.docs()
            return
        if path == "/app":
            body = (ROOT / "app" / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/openapi.json":
            body = (ROOT / "exports" / "openapi.yaml").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/yaml; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/gear":
            self.list_gear(query)
            return
        if path == "/api/clients":
            self.send_json(200, {"status": "ok", "data": db["clients"]})
            return
        if path == "/api/rentals":
            self.list_rentals(query)
            return
        if path == "/api/weather":
            self.get_weather(query)
            return
        if path == "/api/me":
            user = self.user_from_token()
            if not user:
                self.send_json(401, {"status": "error", "message": "Нужен токен"})
                return
            self.send_json(200, {"status": "ok", "data": {"id": user["id"], "email": user["email"], "full_name": user["full_name"]}})
            return
        if path.startswith("/api/gear/"):
            tail = path[len("/api/gear/") :]
            if tail.endswith("/summary"):
                self.gear_summary(tail[: -len("/summary")])
                return
            self.get_gear(tail)
            return
        self.send_json(404, {"status": "error", "message": "Нет такого пути"})

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        try:
            body = self.read_json()
        except json.JSONDecodeError:
            self.send_json(400, {"status": "error", "message": "Нужен JSON"})
            return
        if path == "/api/auth/login":
            self.login(body)
            return
        if path == "/api/auth/signup":
            self.signup(body)
            return
        if path == "/api/gear":
            if not self.user_from_token():
                self.send_json(401, {"status": "error", "message": "Нужен токен"})
                return
            self.create_gear(body)
            return
        if path == "/api/rentals":
            self.create_rental(body)
            return
        self.send_json(404, {"status": "error", "message": "Нет такого пути"})

    def do_PATCH(self):
        path = urlparse(self.path).path.rstrip("/")
        if not path.startswith("/api/gear/"):
            self.send_json(404, {"status": "error", "message": "Нет такого пути"})
            return
        if not self.user_from_token():
            self.send_json(401, {"status": "error", "message": "Нужен токен"})
            return
        try:
            body = self.read_json()
        except json.JSONDecodeError:
            self.send_json(400, {"status": "error", "message": "Нужен JSON"})
            return
        self.patch_gear(path[len("/api/gear/") :], body)

    def do_DELETE(self):
        path = urlparse(self.path).path.rstrip("/")
        if not path.startswith("/api/gear/"):
            self.send_json(404, {"status": "error", "message": "Нет такого пути"})
            return
        if not self.user_from_token():
            self.send_json(401, {"status": "error", "message": "Нужен токен"})
            return
        self.delete_gear(path[len("/api/gear/") :])

    def list_gear(self, query):
        rows = filter_gear(query)
        if rows is None:
            self.send_json(400, {"status": "error", "message": "Неверная категория, сортировка или страница"})
            return
        paging = page_args(query)
        if paging is None:
            self.send_json(400, {"status": "error", "message": "page и per_page должны быть числами"})
            return
        page, per_page = paging
        start = (page - 1) * per_page
        chunk = rows[start : start + per_page]
        pages = (len(rows) + per_page - 1) // per_page if rows else 0
        self.send_json(
            200,
            {
                "status": "ok",
                "data": chunk,
                "meta": {"page": page, "per_page": per_page, "total": len(rows), "pages": pages},
            },
        )

    def get_gear(self, raw_id):
        try:
            gear_id = int(raw_id)
        except ValueError:
            self.send_json(400, {"status": "error", "message": "id должен быть числом"})
            return
        row = gear_by_id(gear_id)
        if not row:
            self.send_json(404, {"status": "error", "message": "Вещь не найдена"})
            return
        self.send_json(200, {"status": "ok", "data": row})

    def gear_summary(self, raw_id):
        try:
            gear_id = int(raw_id)
        except ValueError:
            self.send_json(400, {"status": "error", "message": "id должен быть числом"})
            return
        row = gear_by_id(gear_id)
        if not row:
            self.send_json(404, {"status": "error", "message": "Вещь не найдена"})
            return
        self.send_json(200, {"status": "ok", "data": summary(row)})

    def list_rentals(self, query):
        rows = list(db["rentals"])
        returned = query.get("returned", [""])[0]
        if returned == "true":
            rows = [row for row in rows if row["returned"]]
        elif returned == "false":
            rows = [row for row in rows if not row["returned"]]
        data = []
        for row in rows:
            gear = gear_by_id(row["gear_id"])
            item = dict(row)
            item["total"] = rental_total(row["days"], gear["daily_price"]) if gear else None
            data.append(item)
        self.send_json(200, {"status": "ok", "data": data})

    def get_weather(self, query):
        city = query.get("city", ["Grodno"])[0].strip() or "Grodno"
        try:
            data = weather(city)
        except (URLError, TimeoutError, KeyError, json.JSONDecodeError) as error:
            self.send_json(502, {"status": "error", "message": "Погодный сервис не ответил: %s" % error})
            return
        if data is None:
            self.send_json(404, {"status": "error", "message": "Город не найден"})
            return
        self.send_json(200, {"status": "ok", "data": data})

    def login(self, body):
        email = body.get("email", "")
        password = body.get("password", "")
        for user in db["users"]:
            if user["email"] == email and user["password"] == password:
                token = secrets.token_hex(16)
                tokens[token] = user
                self.send_json(200, {"status": "ok", "data": {"token": token}})
                return
        self.send_json(401, {"status": "error", "message": "Неверная почта или пароль"})

    def signup(self, body):
        email = str(body.get("email", "")).strip()
        password = str(body.get("password", ""))
        full_name = str(body.get("full_name", "")).strip()
        if not email or not password or not full_name:
            self.send_json(400, {"status": "error", "message": "Нужны email, password и full_name"})
            return
        if any(user["email"] == email for user in db["users"]):
            self.send_json(409, {"status": "error", "message": "Такая почта уже есть"})
            return
        user = {"id": next_id(db["users"]), "email": email, "password": password, "full_name": full_name}
        db["users"].append(user)
        token = secrets.token_hex(16)
        tokens[token] = user
        self.send_json(201, {"status": "ok", "data": {"token": token, "id": user["id"]}})

    def create_gear(self, body):
        title = str(body.get("title", "")).strip()
        category = body.get("category")
        if not title or category not in CATEGORIES:
            self.send_json(400, {"status": "error", "message": "Нужны title и category из tent, sleep, cook, light, pack"})
            return
        try:
            price = float(body.get("daily_price"))
            weight = int(body.get("weight_g"))
        except (TypeError, ValueError):
            self.send_json(400, {"status": "error", "message": "daily_price и weight_g должны быть числами"})
            return
        row = {
            "id": next_id(db["gear"]),
            "title": title,
            "category": category,
            "daily_price": price,
            "weight_g": weight,
            "available": bool(body.get("available", True)),
        }
        db["gear"].append(row)
        self.send_json(201, {"status": "ok", "data": row})

    def patch_gear(self, raw_id, body):
        try:
            gear_id = int(raw_id)
        except ValueError:
            self.send_json(400, {"status": "error", "message": "id должен быть числом"})
            return
        row = gear_by_id(gear_id)
        if not row:
            self.send_json(404, {"status": "error", "message": "Вещь не найдена"})
            return
        if "title" in body:
            row["title"] = str(body["title"]).strip()
        if "category" in body:
            if body["category"] not in CATEGORIES:
                self.send_json(400, {"status": "error", "message": "Неизвестная категория"})
                return
            row["category"] = body["category"]
        if "daily_price" in body:
            row["daily_price"] = float(body["daily_price"])
        if "weight_g" in body:
            row["weight_g"] = int(body["weight_g"])
        if "available" in body:
            row["available"] = bool(body["available"])
        self.send_json(200, {"status": "ok", "data": row})

    def delete_gear(self, raw_id):
        try:
            gear_id = int(raw_id)
        except ValueError:
            self.send_json(400, {"status": "error", "message": "id должен быть числом"})
            return
        before = len(db["gear"])
        db["gear"] = [row for row in db["gear"] if row["id"] != gear_id]
        if len(db["gear"]) == before:
            self.send_json(404, {"status": "error", "message": "Вещь не найдена"})
            return
        self.send_json(200, {"status": "ok", "data": {"deleted": gear_id}})

    def create_rental(self, body):
        try:
            client_id = int(body.get("client_id"))
            gear_id = int(body.get("gear_id"))
            days = int(body.get("days"))
        except (TypeError, ValueError):
            self.send_json(400, {"status": "error", "message": "Нужны client_id, gear_id и days"})
            return
        if not any(row["id"] == client_id for row in db["clients"]):
            self.send_json(404, {"status": "error", "message": "Клиент не найден"})
            return
        gear = gear_by_id(gear_id)
        if not gear:
            self.send_json(404, {"status": "error", "message": "Вещь не найдена"})
            return
        if days < 1:
            self.send_json(400, {"status": "error", "message": "days должен быть больше нуля"})
            return
        row = {
            "id": next_id(db["rentals"]),
            "client_id": client_id,
            "gear_id": gear_id,
            "starts_at": body.get("starts_at") or "2026-11-27T08:00:00Z",
            "days": days,
            "returned": False,
        }
        db["rentals"].append(row)
        data = dict(row)
        data["total"] = rental_total(days, gear["daily_price"])
        self.send_json(201, {"status": "ok", "data": data})

    def docs(self):
        page = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Senkel Trail API</title>
<style>
body { font-family: Georgia, serif; margin: 32px auto; max-width: 760px; color: #14221c; }
h1 { font-weight: normal; }
.surname { color: #1b4332; font-weight: bold; }
code { font-family: Consolas, monospace; }
</style>
</head>
<body>
<p class="surname">Senkel</p>
<h1>lab8-senkel-api</h1>
<p>Прокат Senkel Trail. Фамилия Senkel видна на этой странице. Описание всех путей лежит в <a href="/openapi.json">openapi.yaml</a>.</p>
<ul>
<li><code>GET /api/gear?category=tent&amp;page=1&amp;per_page=5&amp;sort=daily_price</code></li>
<li><code>GET /api/gear/1</code></li>
<li><code>GET /api/gear/1/summary</code></li>
<li><code>GET /api/rentals?returned=false</code></li>
<li><code>GET /api/weather?city=Grodno</code></li>
<li><code>POST /api/auth/login</code> с почтой senkel@lab8.local</li>
<li><code>PATCH /api/gear/1</code> только с заголовком Authorization</li>
</ul>
</body>
</html>
"""
        body = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    load()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("Senkel Trail API http://%s:%d/docs" % (HOST, PORT))
    server.serve_forever()


if __name__ == "__main__":
    main()
