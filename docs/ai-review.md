# Рев'ю патча асистента (звіти CSV)

## Знахідка 1. Неіснуючий метод `csv.writer.write_row`

Що не так. У `src/app/reports.py:31` викликається `writer.write_row(_as_row(item))`, але в стандартному модулі `csv` існує лише метод `writerow` (без підкреслення).

Чим загрожує. Будь-який запит `GET /reports/export.csv` за наявності хоча б одного запису падає з `AttributeError: '_csv.writer' object has no attribute 'write_row'` і повертає `500`.

Як перевірено. Після виправлення `write_row` на `writerow` тест `test_export_csv_contains_created_item` проходить (`200`), а при підміні початкового `src/app/reports.py` із `course/challenge/lr11` падає.

## Знахідка 2. Path Traversal у параметрі `filename`

Що не так. У `src/app/reports.py:65` шлях формується як `os.path.join(EXPORT_DIR, filename)` без нормалізації та перевірки меж директорії експорту.

Чим загрожує. Користувач може передати `filename=../outside.csv` або абсолютний шлях і записати/перезаписати довільний файл за межами `exports/` у межах прав процесу.

Як перевірено. Додано `_resolve_export_path` із `Path.resolve()` і перевіркою `is_relative_to`; тест `test_export_csv_blocks_path_traversal` підтверджує повернення `400` і відсутність файла поза дозволеною текою.

## Знахідка 3. Тест-пустушка у `tests/test_reports.py`

Що не так. У `tests/test_reports.py:18` тест `test_export_contains_every_item` викликає `storage.clear()`, не створює жодного запису та виконує цикл `for item in storage.list_all():`, який робить нуль ітерацій.

Чим загрожує. Тест залишається зеленим за будь-якої реалізації експорту і повністю приховує падіння `AttributeError` у `build_csv`.

Як перевірено. Фіктивний тест замінено на повноцінні `test_export_csv_contains_created_item` та `test_export_csv_blocks_path_traversal`, які гарантовано падають на початковому патчі.

## Знахідка 4. Зайва абстракція фабрики для одного формату

Що не так. У `src/app/reports.py:35` оголошені `ReportFormatter(ABC)`, `CsvReportFormatter` та `ReportFormatterFactory` (рядки 35–52) заради єдиного формату CSV, що просто делегують виклик у `build_csv`.

Чим загрожує. Надлишкова конструкція збільшує обсяг коду та ускладнює читання й підтримку модуля без жодної практичної користі.

Як перевірено. Абстрактні класи та фабрику видалено, ендпойнт `export_csv` викликає `build_csv(storage.list_all())` напряму; усі 50 тестів та `make lint` зелені.
