# visual-programming-labs-Senkel

Репозиторий лабораторных работ по курсу **Технологии визуального программирования** (ГрГУ, Сенкель Я.В.).

## Структура

- `lab1/` — лабораторная работа №1: моделирование процесса с Git и визуальными нотациями (BPMN, UML Activity, Sequence, Flowchart). Тема: бронирование номера в отеле.
- `lab2/` — лабораторная работа №2: Node-RED. Потоки в `lab2/flows/`, описание API в `lab2/docs/api.md`, отчёт в `lab2/docs/report.md`. Запуск: `npm install` и `npm start` в папке `lab2` (редактор на http://localhost:1880).
- `lab3/` — лабораторная работа №3: Bubble, каталог «Зелёный подоконник». Отчёт в `lab3/docs/report.md`, скриншоты в `lab3/screenshots/`. Dev-версия: https://senkelyv24.bubbleapps.io/version-test
- `lab4/` — лабораторная работа №4: n8n. Сценарии в `lab4/flows/`, отчёт в `lab4/docs/report.md`, Redis в `lab4/docs/redis.md`. Запуск без Docker: `npm install` и `npm start` в папке `lab4` (редактор на http://localhost:5678). Файл `docker-compose.yml` — запуск из условия, когда Docker есть.
- `lab5/` — лабораторная работа №5: TypeBot, бот «Зелёный подоконник». Экспорты в `lab5/exports/`, отчёт в `lab5/docs/report.md`. Редактор поднимается через `docker compose up -d` в папке `lab5`, когда установлен Docker.
- `lab6/` — лабораторная работа №6: Kodular, приложение «Приветствие» `lab6-senkel-hello`. Проект в `lab6/exports/lab6-senkel.aia`, отчёт в `lab6/docs/report.md`. Собрать архив заново: `python build_aia.py` в папке `lab6`.
- `lab7/` — лабораторная работа №7: Notion, картотека Senkel's Camera Bench. Экспорт Markdown, HTML и CSV в `lab7/exports/`, отчёт в `lab7/docs/report.md`. Собрать экспорт заново: `python build_export.py` в папке `lab7`.
- `lab8/` — лабораторная работа №8: Xano, прокат Senkel Trail, workspace `lab8-senkel-api`. Данные в `lab8/seed/`, описание API в `lab8/exports/openapi.yaml`, отчёт в `lab8/docs/report.md`. Проверка путей: `python server.py` в папке `lab8`, страница http://127.0.0.1:8088/docs.
