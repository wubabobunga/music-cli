import logging
from typing import Any, Callable, Dict, Iterator, List

Track = Dict[str, Any]
FilterFunc = Callable[[List[Track]], List[Track]]
logger = logging.getLogger("musiccli")

class MusicPipeline:
    def __init__(self, filters: List[FilterFunc]) -> None:
        self._filters: List[FilterFunc] = list(filters)

    def process(self, tracks: List[Track], verbose: bool = True) -> List[Track]:
        cur = tracks
        logger.debug("Старт конвейера")
        for f in self._filters:
            cur = f(cur)
            logger.debug(f"[{f.__name__}] осталось треков: {len(cur)}")
        logger.debug("Конец конвейера")
        return cur

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[FilterFunc]:
        return iter(self._filters)
