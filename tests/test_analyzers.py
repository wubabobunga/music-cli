import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest
from musiccli.analyzers import Playlist
from musiccli.factories import create_genre_filter, create_duration_filter

@pytest.fixture
def playlist_tracks():
    return [
        {"title": "Song 1", "genre": "Rock", "duration": 180},
        {"title": "Song 2", "genre": "Rock", "duration": 220},
        {"title": "Song 3", "genre": "Pop", "duration": 190},
        {"title": "Song 4", "genre": "Jazz", "duration": 240},
    ]

def test_playlist_len_returns_track_count(playlist_tracks):
    assert len(Playlist(playlist_tracks)) == 4

def test_playlist_call_filters_and_updates_history(playlist_tracks):
    pl = Playlist(playlist_tracks)
    pl(create_genre_filter("Rock"))
    pl(create_duration_filter(200))
    assert len(pl) == 1
    assert pl.tracks[0]["title"] == "Song 1"
    assert pl.history() == ["genre_filter_Rock", "duration_filter_lte_200"]

def test_playlist_str_formatting(playlist_tracks):
    output = str(Playlist(playlist_tracks))
    assert "Плейлист: Song 1, Song 2, Song 3" in output
    assert "и ещё 1 треков" in output
    assert "Всего треков: 4" in output

def test_playlist_initial_history_is_empty(playlist_tracks):
    assert Playlist(playlist_tracks).history() == []
