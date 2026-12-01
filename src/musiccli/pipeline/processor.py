from typing import List, Dict, Any, Callable, Iterator
Track = Dict[str, Any]
FilterFunc = Callable[[List[Track]], List[Track]]

class MusicPipeline:
    def __init__(self, filters: List[FilterFunc]) -> None:
        self._filters: List[FilterFunc] = list(filters)

    def process(self, tracks: List[Track], verbose: bool = True) -> List[Track]:
        cur = tracks
        if verbose:
            print("Старт конвейера:")
        for f in self._filters:
            cur = f(cur)
            if verbose:
                print(f"Фильтр: {f.__name__} | Осталось треков: {len(cur)}")
        if verbose:
            print("Конец конвейера")
        return cur

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[FilterFunc]:
        return iter(self._filters)
