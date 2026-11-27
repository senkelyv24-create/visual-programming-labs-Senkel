# -*- coding: utf-8 -*-
"""Записывает lab8/seed/*.json — данные проката Senkel Trail."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "seed"

CLIENTS = [
    (1, "Сенкель Ярослав", "+375291110001", "2024-03-01T10:00:00Z", True),
    (2, "Коваль Анна", "+375291110002", "2024-04-12T10:00:00Z", True),
    (3, "Мороз Павел", "+375291110003", "2024-05-03T10:00:00Z", True),
    (4, "Гриц Елена", "+375291110004", "2024-06-18T10:00:00Z", True),
    (5, "Савич Илья", "+375291110005", "2024-07-09T10:00:00Z", False),
    (6, "Романова Дарья", "+375291110006", "2024-08-21T10:00:00Z", True),
    (7, "Петров Никита", "+375291110007", "2024-09-02T10:00:00Z", True),
    (8, "Лебедь Мария", "+375291110008", "2024-10-14T10:00:00Z", True),
    (9, "Орлов Артём", "+375291110009", "2025-01-11T10:00:00Z", True),
    (10, "Волк Ольга", "+375291110010", "2025-03-19T10:00:00Z", True),
    (11, "Крот Денис", "+375291110011", "2025-06-07T10:00:00Z", True),
    (12, "Ясень Алина", "+375291110012", "2025-09-23T10:00:00Z", True),
]

GEAR = [
    (1, "Палатка Senkel 2", "tent", 18.5, 2400, True),
    (2, "Тент 3x3", "tent", 12.0, 1800, True),
    (3, "Спальник +5", "sleep", 7.5, 1100, True),
    (4, "Коврик пенка", "sleep", 2.0, 400, False),
    (5, "Горелка газовая", "cook", 4.5, 280, True),
    (6, "Котёл 1 л", "cook", 1.5, 180, True),
    (7, "Фонарь налобный", "light", 2.5, 90, True),
    (8, "Кемпинговая лампа", "light", 3.0, 220, True),
    (9, "Рюкзак 50 л", "pack", 9.0, 1300, True),
    (10, "Гермомешок 20 л", "pack", 1.2, 140, True),
    (11, "Треккинговые палки", "pack", 3.5, 520, False),
    (12, "Сидушка", "sleep", 0.8, 60, True),
]

RENTALS = [
    (1, 1, 1, "2026-06-12T08:00:00Z", 3, True),
    (2, 2, 3, "2026-06-18T08:00:00Z", 2, True),
    (3, 3, 9, "2026-07-01T08:00:00Z", 5, True),
    (4, 4, 5, "2026-07-14T08:00:00Z", 4, True),
    (5, 6, 2, "2026-08-02T08:00:00Z", 2, True),
    (6, 7, 7, "2026-08-20T08:00:00Z", 6, True),
    (7, 8, 6, "2026-09-03T08:00:00Z", 3, True),
    (8, 9, 10, "2026-09-15T08:00:00Z", 7, True),
    (9, 10, 8, "2026-10-01T08:00:00Z", 2, True),
    (10, 11, 12, "2026-10-18T08:00:00Z", 4, True),
    (11, 1, 3, "2026-11-20T08:00:00Z", 3, False),
    (12, 12, 1, "2026-11-22T08:00:00Z", 2, False),
]

INSPECTIONS = [
    (1, 1, "2026-11-01T12:00:00Z", True, "Дуги целые, тент без дыр"),
    (2, 2, "2026-10-20T12:00:00Z", True, "Колья на месте"),
    (3, 3, "2026-11-18T12:00:00Z", True, "Молния ходит"),
    (4, 4, "2026-09-01T12:00:00Z", False, "Порван угол, в прокат не давать"),
    (5, 5, "2026-10-11T12:00:00Z", True, "Пьезо щёлкает"),
    (6, 6, "2026-10-11T12:00:00Z", True, "Крышка плотная"),
    (7, 7, "2026-11-05T12:00:00Z", True, "Свет ровный"),
    (8, 8, "2026-11-05T12:00:00Z", True, "Батареи свежие"),
    (9, 9, "2026-09-28T12:00:00Z", True, "Швы целые"),
    (10, 10, "2026-09-28T12:00:00Z", True, "Клапан держит"),
    (11, 11, "2026-08-30T12:00:00Z", False, "Сломан фиксатор, в ремонте"),
    (12, 12, "2026-11-02T12:00:00Z", True, "Пенка не рвётся"),
]


def dump(name, rows):
    (OUT / name).write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dump(
        "clients.json",
        [
            {"id": i, "full_name": name, "phone": phone, "member_since": since, "active": active}
            for i, name, phone, since, active in CLIENTS
        ],
    )
    dump(
        "gear.json",
        [
            {
                "id": i,
                "title": title,
                "category": category,
                "daily_price": price,
                "weight_g": weight,
                "available": available,
            }
            for i, title, category, price, weight, available in GEAR
        ],
    )
    dump(
        "rentals.json",
        [
            {
                "id": i,
                "client_id": client,
                "gear_id": gear,
                "starts_at": starts,
                "days": days,
                "returned": returned,
            }
            for i, client, gear, starts, days, returned in RENTALS
        ],
    )
    dump(
        "inspections.json",
        [
            {"id": i, "gear_id": gear, "checked_at": checked, "passed": passed, "note": note}
            for i, gear, checked, passed, note in INSPECTIONS
        ],
    )
    dump(
        "users.json",
        [
            {
                "id": 1,
                "email": "senkel@lab8.local",
                "password": "senkel-lab8",
                "full_name": "Сенкель Ярослав",
            }
        ],
    )
    print("seed ok", OUT)


if __name__ == "__main__":
    main()
