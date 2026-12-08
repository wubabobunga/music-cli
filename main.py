import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from musiccli import MusicPipeline, Playlist, __version__, setup_logging
from musiccli.factories import create_bpm_filter, create_duration_filter, create_genre_filter

Track = Dict[str, Any]
LOG_PATH = Path("data") / "app.log"
logger = logging.getLogger("musiccli")

def load_data(filepath: Path) -> List[Track]:
    if not filepath.exists():
        logger.error(f"Входной файл '{filepath}' не найден.")
        sys.exit(1)
    if filepath.is_dir():
        logger.error(f"Путь '{filepath}' указывает на директорию, а не на файл.")
        sys.exit(1)
    try:
        content = filepath.read_text(encoding="utf-8")
    except PermissionError:
        logger.error(f"Нет прав на чтение файла '{filepath}'.")
        sys.exit(1)
    if not content.strip():
        logger.warning(f"Файл '{filepath}' пуст. Работаем с пустым списком.")
        return []
    try:
        data = json.loads(content)
    except json.JSONDecodeError as err:
        logger.error(f"Ошибка формата JSON в файле '{filepath}': {err}")
        sys.exit(3)
    if not isinstance(data, list):
        logger.error(f"Ошибка структуры в '{filepath}': ожидался список треков (list).")
        sys.exit(3)
    logger.info(f"Загружено треков: {len(data)}")
    return data

def save_data(filepath: Path, data: List[Track]) -> None:
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(data, ensure_ascii=False, indent=2)
        filepath.write_text(serialized, encoding="utf-8")
        logger.info(f"Результат сохранён в {filepath} ({len(data)} треков)")
    except PermissionError:
        logger.error(f"Нет прав на запись в '{filepath}'.")
        sys.exit(2)

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CLI-утилита для фильтрации и анализа музыкальной библиотеки (вариант Closure_5).")
    parser.add_argument("-i", "--input", required=True, type=str, help="Путь к входному JSON-файлу с треками")
    parser.add_argument("-o", "--output", default="data/output.json", type=str, help="Путь к выходному файлу")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"], default="process", help="Режим работы")
    parser.add_argument("-v", "--verbose", action="store_true", help="Подробный вывод (DEBUG)")
    parser.add_argument("--genre", type=str, default=None, help="Фильтр по жанру")
    parser.add_argument("--max-duration", type=int, default=None, help="Максимальная длительность")
    parser.add_argument("--bpm", nargs=2, type=int, metavar=("MIN_BPM", "MAX_BPM"), default=None, help="Диапазон BPM")
    return parser.parse_args()

def build_filters(args: argparse.Namespace) -> List[Any]:
    filters = []
    if args.genre is not None:
        filters.append(create_genre_filter(args.genre))
    if args.max_duration is not None:
        filters.append(create_duration_filter(args.max_duration))
    if args.bpm is not None:
        filters.append(create_bpm_filter(args.bpm[0], args.bpm[1]))
    return filters

def mode_process(tracks: List[Track], filters: List[Any], output_path: Path) -> None:
    if not filters:
        logger.warning("Фильтры не заданы, возвращаю исходные данные.")
        save_data(output_path, tracks)
        return
    pipeline = MusicPipeline(filters)
    current = pipeline.process(tracks)
    save_data(output_path, current)
    print(f"Готово! Отфильтровано треков: {len(current)}. Сохранено в {output_path}")

def mode_analyze(tracks: List[Track], filters: List[Any]) -> None:
    playlist = Playlist(tracks)
    if not filters:
        logger.warning("Режим analyze запущен без фильтров.")
    for f in filters:
        playlist(f)
        logger.debug(f"Playlist применил {f.__name__}: осталось {len(playlist)} треков")
    print(playlist)
    print(f"История применённых фильтров: {playlist.history()}")

def mode_stats(tracks: List[Track]) -> None:
    playlist = Playlist(tracks)
    total = len(playlist)
    if total == 0:
        logger.warning("Плейлист пуст (0 треков).")
        print("Статистика: плейлист пуст (0 треков).")
        return
    genres = sorted({t.get("genre", "Unknown") for t in playlist.tracks})
    durations = [t.get("duration", 0) for t in playlist.tracks]
    bpms = [t.get("bpm", 0) for t in playlist.tracks]
    print(f"Всего треков: {total}")
    print(f"Уникальные жанры ({len(genres)}): {', '.join(genres)}")
    print(f"Длительность (сек): мин={min(durations)}, макс={max(durations)}, средн={sum(durations)/total:.1f}")
    print(f"Темп (BPM): мин={min(bpms)}, макс={max(bpms)}, средн={sum(bpms)/total:.1f}")
    logger.info(f"Выведена статистика по {total} трекам")

def main() -> int:
    args = parse_args()
    setup_logging(LOG_PATH, verbose=args.verbose)
    logger.info(f"Запуск musiccli v{__version__}")
    tracks = load_data(Path(args.input))
    filters = build_filters(args)
    if args.mode == "process":
        mode_process(tracks, filters, Path(args.output))
    elif args.mode == "analyze":
        mode_analyze(tracks, filters)
    elif args.mode == "stats":
        mode_stats(tracks)
    logger.info("Работа завершена")
    return 0

if __name__ == "__main__":
    sys.exit(main())
