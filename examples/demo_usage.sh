#!/usr/bin/env bash
set -e

echo "=== 1. Режим process: фильтрация по категории 'учёба' и поиск пересечений ==="
python main.py -i data/schedule.json --mode process --category "учёба" -o data/output.json

echo "=== 2. Режим analyze: группировка по дням начиная с 2026-12-08 ==="
python main.py -i data/schedule.json --mode analyze --after-date 2026-12-08 -o data/output.json

echo "=== 3. Режим stats: статистика по событиям от 60 минут с подробным логом (-v) ==="
python main.py -i data/schedule.json --mode stats --min-duration 60 -o data/output.json -v

echo "=== 4. Проверка справки (--help) ==="
python main.py --help
