# -*- coding: utf-8 -*-
"""Собирает CSV, Markdown и HTML для лабораторной 7 (картотека Senkel Camera Bench)."""

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "exports"
TODAY = date(2026, 11, 27)

CAMERAS = [
    ("Zenit-E", "Zenit", "35mm", 1972, "2024-03-12", "в ремонте", "учебный"),
    ("Zenit-TTL", "Zenit", "35mm", 1981, "2024-06-02", "на полке", "учебный"),
    ("FED-2", "FED", "35mm", 1958, "2023-11-18", "готов", "редкий"),
    ("FED-5", "FED", "35mm", 1977, "2025-01-09", "в ремонте", "учебный"),
    ("Zorki-4", "Zorki", "35mm", 1964, "2024-09-21", "на полке", "редкий"),
    ("Kiev-4", "Kiev", "35mm", 1960, "2022-12-01", "готов", "редкий"),
    ("Kiev-88", "Kiev", "120", 1984, "2025-04-14", "в ремонте", "средний формат"),
    ("Praktica LTL", "Praktica", "35mm", 1973, "2024-02-28", "готов", "учебный"),
    ("Smena-8M", "Lomo", "35mm", 1975, "2025-08-03", "на полке", "учебный"),
    ("Lubitel-166", "Lomo", "120", 1980, "2023-05-19", "готов", "средний формат"),
    ("Moskva-5", "KMZ", "120", 1958, "2024-11-11", "в ремонте", "средний формат"),
    ("Agfa Isolette", "Other", "120", 1952, "2021-07-30", "продан", "редкий"),
]

REPAIRS = [
    ("Шторки Zenit-E", "Zenit-E", "2026-11-02", "", 45, "диагностика"),
    ("Дальномер FED-5", "FED-5", "2026-10-20", "", 30, "запчасти"),
    ("Задник Kiev-88", "Kiev-88", "2026-09-15", "", 80, "сборка"),
    ("Мех Moskva-5", "Moskva-5", "2026-11-10", "", 25, "диагностика"),
    ("Чистка FED-2", "FED-2", "2026-08-01", "2026-08-12", 15, "готов"),
    ("Юстировка Kiev-4", "Kiev-4", "2026-07-04", "2026-07-18", 40, "готов"),
    ("Затвор Praktica", "Praktica LTL", "2026-06-11", "2026-06-20", 35, "готов"),
    ("Объектив Lubitel", "Lubitel-166", "2026-05-02", "2026-05-09", 20, "готов"),
    ("Протяжка Zenit-TTL", "Zenit-TTL", "2026-04-16", "2026-04-22", 18, "готов"),
    ("Шторки Zorki-4", "Zorki-4", "2026-03-03", "2026-03-28", 55, "готов"),
    ("Корпус Smena-8M", "Smena-8M", "2026-02-14", "2026-02-16", 8, "готов"),
    ("Мех Agfa Isolette", "Agfa Isolette", "2025-12-01", "2026-01-20", 60, "готов"),
]

PARTS = [
    ("Шторки матерчатые", "шторки", 22, 4, "Zenit-E; Zenit-TTL; Zorki-4"),
    ("Пружина затвора", "пружина", 3.5, 15, "Zenit-E; FED-5; Praktica LTL"),
    ("Зеркало дальномера", "дальномер", 12, 2, "FED-2; FED-5; Kiev-4"),
    ("Кожзам чёрный", "кожзам", 6, 8, "Zenit-E; Zenit-TTL; FED-5"),
    ("Мех 6x9", "кожзам", 28, 1, "Moskva-5; Agfa Isolette"),
    ("Экран фокусировочный", "объектив", 18, 2, "Kiev-88"),
    ("Объектив T-22", "объектив", 40, 1, "Lubitel-166"),
    ("Крышка корпуса", "кожзам", 4, 6, "Smena-8M"),
    ("Шестерня протяжки", "пружина", 7, 5, "Zorki-4; FED-2"),
    ("Призма TTL", "дальномер", 25, 1, "Zenit-TTL"),
    ("Задняя крышка 6x6", "кожзам", 15, 2, "Kiev-88"),
    ("Трос спуска", "пружина", 2.5, 10, "Praktica LTL; Kiev-4"),
]

FRAMES = [
    ("Двор, пасмурно", "Zenit-E", "2026-11-18", "1/125", 5.6, True),
    ("Окно мастерской", "Zenit-TTL", "2026-11-12", "1/60", 2.8, True),
    ("Забор после чистки", "FED-2", "2026-08-12", "1/250", 8, True),
    ("Проба дальномера", "FED-5", "2026-10-28", "1/30", 2, False),
    ("Мост через Нёман", "Zorki-4", "2026-03-28", "1/125", 4, True),
    ("Портрет у стены", "Kiev-4", "2026-07-18", "1/60", 2.8, True),
    ("Двор, 6x6", "Kiev-88", "2026-09-20", "1/125", 4, False),
    ("Лестница корпуса", "Praktica LTL", "2026-06-20", "1/250", 8, True),
    ("Цветок на окне", "Smena-8M", "2026-02-16", "1/60", 8, True),
    ("Скамейка в парке", "Lubitel-166", "2026-05-09", "1/125", 5.6, True),
    ("Крыша, мех", "Moskva-5", "2026-11-15", "1/30", 4.5, False),
    ("Набережная", "Agfa Isolette", "2026-01-20", "1/100", 6.3, True),
]


def parse_date(value):
    year, month, day = (int(part) for part in value.split("-"))
    return date(year, month, day)


def days_open(opened, closed):
    end = TODAY if not closed else parse_date(closed)
    return (end - parse_date(opened)).days


def status_text(status, days):
    if status == "готов":
        return "закрыт за %d дн." % days
    if days > 14:
        return "просрочен, %d дн." % days
    return "в работе %d дн." % days


def write_csv(name, header, rows):
    path = OUT / name
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def camera_rows():
    spent = {name: 0 for name, *_ in CAMERAS}
    count = {name: 0 for name, *_ in CAMERAS}
    opened = {name: 0 for name, *_ in CAMERAS}
    for _, camera, _, _, cost, status in REPAIRS:
        spent[camera] += cost
        count[camera] += 1
        if status != "готов":
            opened[camera] += 1
    rows = []
    for name, brand, fmt, year, acquired, condition, tag in CAMERAS:
        rows.append((name, brand, fmt, year, acquired, condition, tag, count[name], opened[name], spent[name]))
    return rows


def repair_rows():
    rows = []
    for title, camera, opened, closed, cost, status in REPAIRS:
        days = days_open(opened, closed)
        rows.append(
            (title, camera, opened, closed, cost, status, days, 0 if status == "готов" else 1, status_text(status, days))
        )
    return rows


def part_rows():
    return [
        (name, kind, price, stock, cameras, round(price * stock, 2))
        for name, kind, price, stock, cameras in PARTS
    ]


def frame_rows():
    rows = []
    for title, camera, shot, shutter, aperture, sharp in FRAMES:
        rows.append((title, camera, shot, shutter, aperture, "да" if sharp else "нет", "годный кадр" if sharp else "переснять"))
    return rows


def markdown(cameras, repairs, parts, frames):
    def table(header, rows):
        lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
        for row in rows:
            lines.append("| " + " | ".join(str(cell) for cell in row) + " |")
        return "\n".join(lines)

    return """# Senkel's Camera Bench

Фамилия: **Senkel**. Группа ИИ-241. Страница `lab7-senkel-notion`.

Картотека мастерской, где я веду плёночные фотоаппараты: что стоит на полке, какой ремонт открыт, какие запчасти лежат в коробке и чем закончился пробный кадр. Снимок данных на 27.11.2026. Это экспорт страницы, его можно заново собрать в Notion импортом CSV.

## Камеры

Свойства: Name (title), Brand (select), Format (select), Year (number), Acquired (date), Condition (select), Tag (multi-select). Связь «Ремонты» приходит из базы заказов. Три колонки справа — rollup.

%s

## Заказы на ремонт

Свойства: Name (title), Camera (relation → Камеры), Opened (date), Closed (date), CostBYN (number), Status (select). IsOpen, DaysOpen и StatusText считаются формулами. В снимке они уже посчитаны на 27.11.2026.

%s

## Запчасти

Свойства: Name (title), Kind (select), PriceBYN (number), InStock (number), Cameras (relation → Камеры), StockValue (formula).

%s

## Пробные кадры

Свойства: Name (title), Camera (relation → Камеры), ShotDate (date), Shutter (select), Aperture (number), Sharp (select), Verdict (formula).

%s

## Формулы, которые вставляются в Notion

DaysOpen у заказа:

```
if(empty(prop("Closed")), dateBetween(now(), prop("Opened"), "days"), dateBetween(prop("Closed"), prop("Opened"), "days"))
```

IsOpen у заказа:

```
if(prop("Status") == "готов", 0, 1)
```

StatusText у заказа:

```
ifs(prop("Status") == "готов", "закрыт за " + format(prop("DaysOpen")) + " дн.", prop("DaysOpen") > 14, "просрочен, " + format(prop("DaysOpen")) + " дн.", "в работе " + format(prop("DaysOpen")) + " дн.")
```

StockValue у запчасти:

```
prop("PriceBYN") * prop("InStock")
```

Verdict у кадра:

```
if(prop("Sharp") == "да", "годный кадр", "переснять")
```

Rollup на камере, связь «Ремонты»:

- Число ремонтов — Count all
- Открытые ремонты — Sum по IsOpen
- Потрачено, Br — Sum по CostBYN

## Кнопки

«Закрыть заказ» на строке ремонта: Status = готов, Closed = время нажатия.

«Следующий этап»: если Status = диагностика, поставить запчасти; иначе если запчасти — поставить сборка; иначе если сборка — поставить готов и записать Closed.

## Представления базы «Заказы»

Таблица со всеми колонками, канбан по Status (диагностика, запчасти, сборка, готов), календарь по Opened.

## Шаблон записи

«Новая диагностика»: Status = диагностика, Opened = сегодня, CostBYN = 0.
""" % (
        table(["Name", "Brand", "Format", "Year", "Acquired", "Condition", "Tag", "Repairs", "Open", "Spent"], cameras),
        table(["Name", "Camera", "Opened", "Closed", "CostBYN", "Status", "DaysOpen", "IsOpen", "StatusText"], repairs),
        table(["Name", "Kind", "PriceBYN", "InStock", "Cameras", "StockValue"], parts),
        table(["Name", "Camera", "ShotDate", "Shutter", "Aperture", "Sharp", "Verdict"], frames),
    )


def html(cameras, repairs, parts, frames):
    def rows(data):
        return "\n".join("<tr>%s</tr>" % "".join("<td>%s</td>" % cell for cell in row) for row in data)

    def head(names):
        return "".join("<th>%s</th>" % name for name in names)

    return """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Senkel's Camera Bench</title>
<style>
body { font-family: Georgia, serif; margin: 32px auto; max-width: 1080px; color: #1c1917; background: #faf7f2; }
h1 { font-weight: normal; }
.surname { color: #9a3412; letter-spacing: 0.04em; }
table { border-collapse: collapse; width: 100%%; margin: 12px 0 28px; background: white; font-size: 14px; }
th, td { border: 1px solid #e7e5e4; padding: 6px 8px; text-align: left; }
th { background: #44403c; color: white; }
code { font-family: Consolas, monospace; font-size: 13px; }
</style>
</head>
<body>
<p class="surname">Senkel · ИИ-241 · lab7-senkel-notion</p>
<h1>Senkel's Camera Bench</h1>
<p>Экспорт страницы картотеки плёночных аппаратов. Фамилия Senkel стоит в шапке. Дата снимка: 27.11.2026.</p>
<h2>Камеры</h2>
<table><tr>%s</tr>%s</table>
<h2>Заказы</h2>
<table><tr>%s</tr>%s</table>
<h2>Запчасти</h2>
<table><tr>%s</tr>%s</table>
<h2>Пробные кадры</h2>
<table><tr>%s</tr>%s</table>
<h2>Формула StatusText</h2>
<p><code>ifs(prop("Status") == "готов", "закрыт за " + format(prop("DaysOpen")) + " дн.", prop("DaysOpen") &gt; 14, "просрочен, " + format(prop("DaysOpen")) + " дн.", "в работе " + format(prop("DaysOpen")) + " дн.")</code></p>
</body>
</html>
""" % (
        head(["Name", "Brand", "Format", "Year", "Acquired", "Condition", "Tag", "Repairs", "Open", "Spent"]),
        rows(cameras),
        head(["Name", "Camera", "Opened", "Closed", "CostBYN", "Status", "DaysOpen", "IsOpen", "StatusText"]),
        rows(repairs),
        head(["Name", "Kind", "PriceBYN", "InStock", "Cameras", "StockValue"]),
        rows(parts),
        head(["Name", "Camera", "ShotDate", "Shutter", "Aperture", "Sharp", "Verdict"]),
        rows(frames),
    )


def main():
    names = {row[0] for row in CAMERAS}
    for row in REPAIRS + FRAMES:
        if row[1] not in names:
            raise SystemExit("Нет камеры %s" % row[1])
    for row in PARTS:
        for camera in row[4].split("; "):
            if camera not in names:
                raise SystemExit("Нет камеры %s" % camera)
    OUT.mkdir(parents=True, exist_ok=True)
    cameras = camera_rows()
    repairs = repair_rows()
    parts = part_rows()
    frames = frame_rows()
    write_csv("cameras.csv", ["Name", "Brand", "Format", "Year", "Acquired", "Condition", "Tag", "Repairs", "Open", "Spent"], cameras)
    write_csv("repairs.csv", ["Name", "Camera", "Opened", "Closed", "CostBYN", "Status", "DaysOpen", "IsOpen", "StatusText"], repairs)
    write_csv("parts.csv", ["Name", "Kind", "PriceBYN", "InStock", "Cameras", "StockValue"], parts)
    write_csv("frames.csv", ["Name", "Camera", "ShotDate", "Shutter", "Aperture", "Sharp", "Verdict"], frames)
    (OUT / "lab7-senkel.md").write_text(markdown(cameras, repairs, parts, frames), encoding="utf-8")
    (OUT / "lab7-senkel.html").write_text(html(cameras, repairs, parts, frames), encoding="utf-8")
    print("cameras", len(cameras), "repairs", len(repairs), "open", sum(row[8] for row in cameras))


if __name__ == "__main__":
    main()
