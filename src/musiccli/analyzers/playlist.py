from typing import List, Dict, Any, Callable
Track = Dict[str, Any]
FilterFunc = Callable[[List[Track]], List[Track]]

class Playlist:
    def __init__(self, initial_tracks: List[Track]) -> None:
        self._tracks: List[Track] = list(initial_tracks)
        self._history: List[str] = []

    def __call__(self, filter_func: FilterFunc) -> "Playlist":
        self._tracks = filter_func(self._tracks)
        self._history.append(filter_func.__name__)
        return self

    def __len__(self) -> int:
        return len(self._tracks)

    def __str__(self) -> str:
        first = [t.get("title", "") for t in self._tracks[:3]]
        s = ", ".join(first)
        if len(self._tracks) > 3:
            s += f" ... и ещё {len(self._tracks) - 3} треков"
        return f"Плейлист: {s}\nВсего треков: {len(self._tracks)}"

    def history(self) -> List[str]:
        return self._history

    @property
    def tracks(self) -> List[Track]:
        return self._tracks
