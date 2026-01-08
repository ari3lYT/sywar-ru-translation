# Инструменты переводчика SYWAR

## Нужно

- Python 3
- Godot 4.3 (или 4.4)

Скачать Godot:
https://godotengine.org/download

## План (по шагам)

1) Распаковать `.pck`:
```
python3 unpack_pck.py SYWAR.pck pck_extracted
```

2) Сделать CSV со всеми строками:
```
python3 strings_to_csv.py pck_extracted strings.csv
```

3) Открыть `strings.csv` в Excel/LibreOffice и заполнить колонку `translation`.

4) Применить перевод через Godot:
```
python3 apply_csv_godot.py pck_extracted strings.csv --godot /path/to/Godot_v4.3-stable_linux.x86_64
```

5) Собрать новый `.pck`:
```
python3 pack_pck.py SYWAR.pck pck_extracted SYWAR_ru.pck
```

6) Переименовать `SYWAR_ru.pck` в `SYWAR.pck` (оригинал сохранить в резервной копии).
