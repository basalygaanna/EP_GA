# ЛР №2 — вариант 5
**Выбор комплекта оборудования для лаборатории при ограничениях по бюджету, мощности и совместимости.**

Полный отчёт: [`REPORT.md`](REPORT.md).

## Требования
Python 3.10+; matplotlib (для графиков).

## Установка и запуск
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m src.experiments
```

Запуск выполняет 20 независимых запусков для каждой из четырёх конфигураций, базовый случайный поиск и формирует CSV/JSON в `results/`, графики в `plots/`. Параметры находятся в `config.json`. Все входные данные приложены в `data/`.

## Тесты
```bash
python -m unittest discover -s tests -v
```
