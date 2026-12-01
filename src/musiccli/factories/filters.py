from typing import Callable, List, Dict, Any
Track = Dict[str, Any]
FilterFunc = Callable[[List[Track]], List[Track]]

def create_genre_filter(genre: str) -> FilterFunc:
    def genre_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if t.get("genre", "").lower() == genre.lower()]
    genre_filter.__name__ = f"genre_filter_{genre}"
    return genre_filter

def create_duration_filter(max_seconds: int) -> FilterFunc:
    def duration_filter(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if t.get("duration", 0) <= max_seconds]
    duration_filter.__name__ = f"duration_filter_lte_{max_seconds}"
    return duration_filter

def create_bpm_filter(min_bpm: int, max_bpm: int) -> FilterFunc:
    def filter_bpm(tracks: List[Track]) -> List[Track]:
        return [t for t in tracks if min_bpm <= t.get("bpm", 0) <= max_bpm]
    filter_bpm.__name__ = f"bpm_filter_{min_bpm}_to_{max_bpm}"
    return filter_bpm

def create_pipeline(filters: List[FilterFunc]) -> FilterFunc:
    def pipeline(tracks: List[Track]) -> List[Track]:
        cur = tracks
        for f in filters:
            cur = f(cur)
        return cur
    pipeline.__name__ = "composite_pipeline"
    return pipeline
