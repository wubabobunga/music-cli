import functools
from typing import Callable, List, Dict, Any

Track = Dict[str, Any]
TrackFilter = Callable[[List[Track]], List[Track]]

def create_genre_filter(genre: str) -> TrackFilter:
    def genre_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if t.get('genre', '') == genre]
    genre_filter.__name__ = f"genre_filter('{genre}')"
    return genre_filter

def create_duration_filter(max_seconds: int) -> TrackFilter:
    def duration_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if t.get('duration', 0) <= max_seconds]
    duration_filter.__name__ = f"duration_filter(<={max_seconds}s)"
    return duration_filter

def create_bpm_filter(min_bpm: int, max_bpm: int) -> TrackFilter:
    def bpm_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if min_bpm <= t.get('bpm', 0) <= max_bpm]
    bpm_filter.__name__ = f"bpm_filter({min_bpm}-{max_bpm})"
    return bpm_filter

def create_pipeline(filters: List[TrackFilter]) -> TrackFilter:
    def pipeline(tracks: List[Track]) -> List[Track]:
        result = tracks
        for f in filters:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline

def log_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper

def count_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper

def retry(times: int = 3) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator

class Playlist:
    def __init__(self, tracks: List[Track], history: List[str] = None):
        self._tracks = list(tracks)
        self._history = list(history) if history is not None else []

    def __call__(self, filter_func: Callable) -> None:
        self._tracks = filter_func(self._tracks)
        name = getattr(filter_func, '__name__', str(filter_func))
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._tracks)

    def __str__(self) -> str:
        preview = self._tracks[:3]
        lines = [f"  - {t.get('title', '?')} ({t.get('genre', '?')}, {t.get('duration', '?')} сек)" for t in preview]
        result = "Плейлист:\n" + "\n".join(lines)
        if len(self._tracks) > 3:
            result += f"\n  ... и ещё {len(self._tracks) - 3} треков"
        return result

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def tracks(self) -> List[Track]:
        return list(self._tracks)

class MusicPipeline:
    def __init__(self, filters: List[TrackFilter]):
        self._filters = list(filters)

    def process(self, tracks: List[Track]) -> List[Track]:
        current = list(tracks)
        for f in self._filters:
            name = getattr(f, '__name__', str(f))
            current = f(current)
            print(f"[{name}] осталось треков: {len(current)}")
        print(f"[FINAL] Итоговый результат: {len(current)} треков")
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self):
        return iter(self._filters)

TRACKS = [
    {"title": "Песня ветра", "genre": "rock", "duration": 180, "bpm": 120},
    {"title": "Ночной город", "genre": "pop", "duration": 210, "bpm": 100},
    {"title": "Осенний блюз", "genre": "rock", "duration": 240, "bpm": 80},
    {"title": "Танцуй со мной", "genre": "pop", "duration": 190, "bpm": 128},
    {"title": "Рассвет", "genre": "ambient", "duration": 300, "bpm": 60},
]

if __name__ == "__main__":
    print(len(create_genre_filter("rock")(TRACKS)))
    print(len(create_duration_filter(200)(TRACKS)))
    print(len(create_bpm_filter(60, 128)(TRACKS)))
    p = create_pipeline([create_genre_filter("rock"), create_duration_filter(200), create_bpm_filter(80, 120)])
    print(len(p(TRACKS)))
    pl1, pl2 = Playlist(TRACKS), Playlist(TRACKS)
    pl1(create_genre_filter("rock"))
    print(pl2.history(), len(pl2))
    res = MusicPipeline([create_genre_filter("pop")]).process(TRACKS)
    print(type(res[0]).__name__)
