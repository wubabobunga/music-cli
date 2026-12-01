"""CLI-утилита для фильтрации и анализа музыкальной библиотеки."""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from musiccli import MusicPipeline, Playlist, __version__
from musiccli.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
)

Track = Dict[str, Any]
LOG_PATH = Path("data") / "app.log"


def write_log(level: str, message: str) -> None:
    """Записывает событие в журнал data/app.log с временной меткой."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{level}] {message}\n"
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(line)


def load_data(filepath: Path) -> List[Track]:
    """Читает JSON-файл с треками и обрабатывает ошибки ввода."""
    if not filepath.exists():
        msg = f"Ошибка: входной файл '{filepath}' не найден."
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        sys.exit(1)

    if filepath.is_dir():
        msg = f"Ошибка: путь '{filepath}' указывает на директорию, а не на файл."
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        sys.exit(1)

    try:
        content = filepath.read_text(encoding="utf-8")
    except PermissionError:
        msg = f"Ошибка: нет прав на чтение файла '{filepath}'."
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        sys.exit(1)

    if not content.strip():
        msg = f"Предупреждение: файл '{filepath}' пуст. Работаем с пустым списком."
        print(msg)
        write_log("WARNING", msg)
        return []

    try:
        data = json.loads(content)
    except json.JSONDecodeError as err:
        msg = f"Ошибка формата JSON в файле '{filepath}': {err}"
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        sys.exit(3)

    if not isinstance(data, list):
        msg = f"Ошибка структуры в '{filepath}': ожидался список треков (list)."
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        sys.exit(3)

    write_log("INFO", f"Загружен файл: {filepath} ({len(data)} треков)")
    return data


def save_data(filepath: Path, data: List[Track]) -> None:
    """Сохраняет результат обработки в JSON-файл."""
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(data, ensure_ascii=False, indent=2)
        filepath.write_text(serialized, encoding="utf-8")
        write_log("INFO", f"Результат сохранён в {filepath} ({len(data)} треков)")
    except PermissionError:
        msg = f"Ошибка: нет прав на запись в '{filepath}'."
        print(msg, file=sys.stderr)
        write_log("ERROR", msg)
        sys.exit(2)


def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="CLI-утилита для фильтрации и анализа музыкальной библиотеки (вариант Closure_5).",
        epilog="Примеры:\n"
               "  python3 main.py -i data/input.json --genre Rock --max-duration 210 -v\n"
               "  python3 main.py -i data/input.json --bpm 110 150 --mode analyze\n"
               "  python3 main.py -i data/input.json --mode stats",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-i", "--input", required=True, type=str, help="Путь к входному JSON-файлу с треками")
    parser.add_argument("-o", "--output", default="data/output.json", type=str, help="Путь к выходному файлу (по умолчанию: data/output.json)")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process", help="Режим работы: process, analyze или stats")
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод промежуточных шагов конвейера")
    parser.add_argument("--genre", type=str, default=None, help="Фильтр по жанру трека (например, Rock)")
    parser.add_argument("--max-duration", type=int, default=None, help="Максимальная длительность трека в секундах")
    parser.add_argument("--bpm", nargs=2, type=int, metavar=("MIN_BPM", "MAX_BPM"), default=None, help="Диапазон темпа BPM (два числа: минимум и максимум)")
    return parser.parse_args()


def build_filters(args: argparse.Namespace) -> List[Any]:
    """Собирает список функций-фильтров из переданных аргументов CLI."""
    filters = []
    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
    if args.max_duration is not None:
        filters.append(create_duration_filter(args.max_duration))
    if args.bpm is not None:
        filters.append(create_bpm_filter(args.bpm[0], args.bpm[1]))
    return filters


def mode_process(tracks: List[Track], filters: List[Any], output_path: Path, verbose: bool) -> None:
    """Режим process: прогоняет треки через MusicPipeline и сохраняет результат."""
    if not filters:
        msg = "Предупреждение: фильтры не заданы, возвращаю исходные данные без изменений."
        print(msg)
        write_log("WARNING", msg)
        save_data(output_path, tracks)
        return

    pipeline = MusicPipeline(filters)
    current = tracks
    if verbose:
        print("Старт конвейера:")
    for f in pipeline:
        current = f(current)
        write_log("INFO", f"Применён фильтр {f.__name__}: осталось {len(current)} треков")
        if verbose:
            print(f"Фильтр: {f.__name__} | Осталось треков: {len(current)}")
    if verbose:
        print("Конец конвейера")

    save_data(output_path, current)
    print(f"Готово! Отфильтровано треков: {len(current)}. Сохранено в {output_path}")


def mode_analyze(tracks: List[Track], filters: List[Any]) -> None:
    """Режим analyze: применяет фильтры через класс Playlist и показывает историю."""
    playlist = Playlist(tracks)
    if not filters:
        print("Предупреждение: фильтры не заданы.")
        write_log("WARNING", "Режим analyze запущен без фильтров")
    for f in filters:
        playlist(f)
        write_log("INFO", f"Playlist применил {f.__name__}: осталось {len(playlist)} треков")

    print(playlist)
    print(f"История применённых фильтров: {playlist.history()}")


def mode_stats(tracks: List[Track]) -> None:
    """Режим stats: выводит сводную статистику по музыкальной библиотеке."""
    playlist = Playlist(tracks)
    total = len(playlist)
    if total == 0:
        print("Статистика: плейлист пуст (0 треков).")
        write_log("INFO", "Выведена статистика по пустому плейлисту")
        return

    genres = sorted({t.get("genre", "Unknown") for t in playlist.tracks})
    durations = [t.get("duration", 0) for t in playlist.tracks]
    bpms = [t.get("bpm", 0) for t in playlist.tracks]

    print(f"Всего треков: {total}")
    print(f"Уникальные жанры ({len(genres)}): {', '.join(genres)}")
    print(f"Длительность (сек): мин={min(durations)}, макс={max(durations)}, средн={sum(durations)/total:.1f}")
    print(f"Темп (BPM): мин={min(bpms)}, макс={max(bpms)}, средн={sum(bpms)/total:.1f}")
    write_log("INFO", f"Выведена статистика по {total} трекам")


def main() -> int:
    """Главная функция запуска CLI."""
    args = parse_args()
    write_log("INFO", f"Запуск musiccli v{__version__} | аргументы: {vars(args)}")

    tracks = load_data(Path(args.input))
    filters = build_filters(args)

    if args.mode == "process":
        mode_process(tracks, filters, Path(args.output), args.verbose)
    elif args.mode == "analyze":
        mode_analyze(tracks, filters)
    elif args.mode == "stats":
        mode_stats(tracks)

    write_log("INFO", "Работа успешно завершена (код 0)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
