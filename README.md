# Русификация SYWAR

Этот репозиторий содержит фанатский перевод на русский для
**SHOOT YOURSELF WITH A RIFLE (SYWAR)** и инструменты для переводчиков.

Игра в репозиторий не входит. Скачайте оригинал здесь:
https://wriks.itch.io/sywar

## Что внутри

- `strings.csv` — таблица перевода (заполняйте колонку `translation`).
- `translator_tools/` — простой набор инструментов + краткая инструкция.
- `tools/` — опциональные скрипты для разработчиков (не нужны для базового перевода).

## Установка перевода (для игроков)

1) Скачайте игру:
https://wriks.itch.io/sywar
2) Сделайте бэкап `SYWAR.pck`.
3) Соберите переведенный `.pck` из вашей копии игры и таблицы перевода:
```
python3 install_translation.py --pck /path/to/SYWAR.pck --godot /path/to/Godot_v4.3-stable_linux.x86_64
```
4) Получится `SYWAR_ru.pck`. Замените им оригинальный `SYWAR.pck` (оригинал сохраните).

## Как сделать свой перевод (для переводчиков)

Требования:
- Python 3
- Godot 4.3 или 4.4

Шаги:
1) Распакуйте оригинальный `.pck`:
```
python3 translator_tools/unpack_pck.py SYWAR.pck pck_extracted
```
2) Выгрузите все строки в CSV:
```
python3 translator_tools/strings_to_csv.py pck_extracted strings.csv
```
3) Откройте `strings.csv` в Excel/LibreOffice и заполните колонку `translation`.
4) Примените перевод через Godot:
```
python3 translator_tools/apply_csv_godot.py pck_extracted strings.csv --godot /path/to/Godot_v4.3-stable_linux.x86_64
```
5) Соберите переведенный `.pck`:
```
python3 translator_tools/pack_pck.py SYWAR.pck pck_extracted SYWAR_ru.pck
```

Если нужен самый простой вариант “в один шаг”, используйте:
```
python3 install_translation.py --pck /path/to/SYWAR.pck --godot /path/to/Godot_v4.3-stable_linux.x86_64
```

## Ссылки

- Страница игры: https://wriks.itch.io/sywar
- Инструкция по инструментам: `translator_tools/README.md`
