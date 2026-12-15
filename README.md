# music-cli

## 1. Описание
Консольная программа и пакет `musiccli` для фильтрации и анализа списка музыкальных треков (вариант `Closure_5`). Сделано на базе 8-й лабораторной работы.

## 2. Возможности
- Фильтрация треков по жанру (`--genre`), максимальной длительности (`--max-duration`) и диапазону BPM (`--bpm`).
- Три режима работы:
  - `process` — прогоняет треки через фильтры и сохраняет результат в новый JSON-файл.
  - `analyze` — фильтрует через класс `Playlist` и показывает историю применённых фильтров.
  - `stats` — считает общую статистику по всем трекам (количество, жанры, среднюю длину и BPM).
- Запись всех действий и ошибок в лог-файл `data/app.log` и возврат стандартных кодов выхода (`0`, `1`, `2`, `3`).

## 3. Структура проекта
```text
music-cli/
├── src/musiccli/
│   ├── factories/      # Функции-фильтры (по жанру, времени, BPM)
│   ├── decorators/     # Декораторы (логирование, счётчик вызовов, повторы)
│   ├── analyzers/      # Класс Playlist с историей фильтрации
│   └── pipeline/       # Конвейер MusicPipeline для пошаговой обработки
├── tests/              # Юнит-тесты (unittest)
├── data/               # Файл с исходными треками (input.json)
├── examples/           # Пример запуска через bash-скрипт (demo_usage.sh)
└── main.py             # Главный файл для запуска из терминала
```

## 4. Установка
```bash
git clone https://github.com
cd music-cli
python3 --version  # Нужен Python 3.10 или новее, сторонние библиотеки ставить не надо
```

## 5. Использование
```bash
# Посмотреть все доступные флаги
python3 main.py --help

# Выбрать рок-треки короче 210 секунд и вывести каждый шаг
python3 main.py -i data/input.json --genre Rock --max-duration 210 --mode process -v

# Отфильтровать по темпу от 110 до 150 BPM и посмотреть историю фильтров
python3 main.py -i data/input.json --bpm 110 150 --mode analyze

# Посмотреть общую статистику по трекам
python3 main.py -i data/input.json --mode stats
```

## 6. Примеры вывода
Если запустить `python3 main.py -i data/input.json --genre Rock --max-duration 210 -v`, в консоли появится:
```text
Старт конвейера:
Фильтр: genre_filter_Rock | Осталось треков: 4
Фильтр: duration_filter_lte_210 | Осталось треков: 2
Конец конвейера
Готово! Отфильтровано треков: 2. Сохранено в data/output.json
```

## 7. Запуск тестов
```bash
python3 -m unittest discover tests -v
```

## 8. Архитектурные решения
Весь основной код вынесен в папку `src/musiccli` и разбит на отдельные модули по задачам (фильтры, декораторы, плейлист, конвейер). Чтение файлов, проверка ошибок и разбор аргументов командной строки вынесены в `main.py`, чтобы не смешивать логику обработки данных с вводом-выводом.

## 9. Автор, группа
Тунёв Виктор ИТ-2-26

## 10. Лицензия
Проект распространяется под лицензией MIT (текст в файле `LICENSE`).


## 11. Логирование

Вместо `print()` в модулях теперь используется стандартный `logging` (настройка в `src/musiccli/logger.py`).
- Логи дописываются в файл `data/app.log` (`mode="a"`).
- По умолчанию в консоль выводятся сообщения уровня `INFO`, `WARNING` и `ERROR`.
- Если запустить программу с флагом `-v` или `--verbose`, в консоль также выводятся сообщения уровня `DEBUG` (шаги конвейера и вызовы декоратора).

## 12. Отладка

Для поиска ошибок использовался отладчик в IDE (точки останова и пошаговый проход по строкам) без `print()`.

### Отчёт по багам (Closure_5)

| № | Где | Как проявлялся | Как нашёл в отладчике | Как исправил |
|---|---|---|---|---|
| 1 | `create_genre_filter` (стр. 28) | Выводил все треки, кроме нужного жанра | Поставил точку останова, увидел сравнение `!= genre` | Заменил `!=` на `==` |
| 2 | `create_duration_filter` (стр. 36) | Пропускал все треки, даже слишком длинные | Посмотрел переменные, `t.get('length', 0)` всегда давал `0` | Поменял ключ `'length'` на `'duration'` |
| 3 | `create_bpm_filter` (стр. 44) | Не брал треки на границах диапазона (60 и 128) | Остановился на условии, увидел строгие знаки `<` | Заменил `<` на `<=` |
| 4 | `create_pipeline` (стр. 53) | Применял только первый и последний фильтр | Зашёл внутрь функции, увидел срез `[filters[0], filters[-1]]` | Убрал срез, пустил цикл по всему `filters` |
| 5 | `Playlist.__init__` (стр. 105) | История одного плейлиста появлялась у другого | Посмотрел значения переменных при создании второго объекта, список `history` был общим | Поставил `history=None` по умолчанию |
| 6 | `Playlist.__len__` (стр. 117) | Возвращал сумму секунд вместо количества треков | Зашёл в `__len__`, увидел `sum(...)` | Заменил на `return len(self._tracks)` |
| 7 | `MusicPipeline.process` (стр. 154) | Возвращал только названия треков вместо самих словарей | Остановился перед `return`, увидел генератор со строками | Вернул просто `current` |

## 13. Профилирование

Для замера скорости работы использовались модули `cProfile` и `timeit`.

```bash
python3 -m cProfile -s cumulative main.py -i data/input.json --genre Rock --mode process
```

### Топ функций по времени (cProfile, 100 прогонов фильтров)
```text
4101 function calls in 0.001 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      100    0.000    0.000    0.001    0.000 /home/wubabobunga/git/music-cli/src/musiccli/factories/filters.py:6(genre_filter)
     2100    0.000    0.000    0.000    0.000 {method 'get' of 'dict' objects}
      100    0.000    0.000    0.000    0.000 /home/wubabobunga/git/music-cli/src/musiccli/factories/filters.py:18(filter_bpm)
      100    0.000    0.000    0.000    0.000 /home/wubabobunga/git/music-cli/src/musiccli/factories/filters.py:12(duration_filter)
     1400    0.000    0.000    0.000    0.000 {method 'lower' of 'str' objects}
      100    0.000    0.000    0.000    0.000 /home/wubabobunga/git/music-cli/src/musiccli/factories/filters.py:17(create_bpm_filter)
      100    0.000    0.000    0.000    0.000 /home/wubabobunga/git/music-cli/src/musiccli/factories/filters.py:5(create_genre_filter)
      100    0.000    0.000    0.000    0.000 /home/wubabobunga/git/music-cli/src/musiccli/factories/filters.py:11(create_duration_filter)
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}
```

### Замеры через timeit (1000 вызовов каждого фильтра)
- `create_genre_filter`: 0.00105 сек
- `create_duration_filter`: 0.00074 сек
- `create_bpm_filter`: 0.00094 сек

### Сравнение режимов (среднее время 1 запуска)
- `process`: 0.0571 сек
- `analyze`: 0.0568 сек
- `stats`: 0.0557 сек

**Что можно улучшить:**
- Основное время уходит на запуск Python и чтение/запись JSON-файла, а сами фильтры отрабатывают за доли миллисекунды.
- В `create_genre_filter` можно вынести `genre.lower()` из цикла, чтобы не переводить строку в нижний регистр на каждом треке заново.

## 14. Тестирование

Для проверки работы модулей используются автотесты на `pytest` (25 тестов в папке `tests/`). Проверяются фабрики фильтров, декораторы, классы `Playlist` и `MusicPipeline`, а также граничные случаи и обработка ошибок.

Запуск всех тестов:
```bash
pytest tests/ -v
```

## 15. Покрытие кода

Замер покрытия выполнен с помощью `coverage`:
```bash
python3 -m coverage run --source=src/musiccli -m pytest tests/ -v
python3 -m coverage report
```

**Результат `coverage report`:**
```text
Name                                    Stmts   Miss  Cover
-----------------------------------------------------------
src/musiccli/__init__.py                    5      0   100%
src/musiccli/analyzers/__init__.py          2      0   100%
src/musiccli/analyzers/playlist.py         24      0   100%
src/musiccli/decorators/__init__.py         2      0   100%
src/musiccli/decorators/tools.py           32      0   100%
src/musiccli/factories/__init__.py          2      0   100%
src/musiccli/factories/filters.py          26      0   100%
src/musiccli/logger.py                     19     16    16%
src/musiccli/pipeline/__init__.py           2      0   100%
src/musiccli/pipeline/processor.py         20      0   100%
-----------------------------------------------------------
TOTAL                                     134     16    88%
```

**Анализ покрытия:**
* Общее покрытие пакета составило **88%** (при норме от 70%).
* Все основные модули (фильтры, декораторы, плейлист и конвейер) покрыты на **100%**.
* Самое низкое покрытие у модуля `logger.py` (**16%**), так как в юнит-тестах проверялась только логика обработки данных без запуска CLI и создания файла логов через `setup_logging()`.
