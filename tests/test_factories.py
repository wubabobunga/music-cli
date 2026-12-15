import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest
from musiccli.factories import (
    create_genre_filter,
    create_duration_filter,
    create_bpm_filter,
    create_pipeline,
)

@pytest.fixture
def sample_tracks():
    return [
        {"title": "Track A", "genre": "Rock", "duration": 180, "bpm": 120},
        {"title": "Track B", "genre": "Pop", "duration": 210, "bpm": 100},
        {"title": "Track C", "genre": "Rock", "duration": 250, "bpm": 140},
        {"title": "Track D", "genre": "Jazz", "duration": 300, "bpm": 90},
    ]

@pytest.mark.parametrize("genre, expected_count", [
    ("Rock", 2), ("rock", 2), ("Pop", 1), ("Metal", 0),
])
def test_genre_filter_parametrized(sample_tracks, genre, expected_count):
    assert len(create_genre_filter(genre)(sample_tracks)) == expected_count

def test_duration_filter_boundary(sample_tracks):
    res = create_duration_filter(210)(sample_tracks)
    assert [t["title"] for t in res] == ["Track A", "Track B"]

def test_bpm_filter_boundary_and_range(sample_tracks):
    res = create_bpm_filter(100, 120)(sample_tracks)
    assert [t["title"] for t in res] == ["Track A", "Track B"]

def test_factories_empty_input():
    assert create_genre_filter("Rock")([]) == []
    assert create_duration_filter(200)([]) == []
    assert create_bpm_filter(80, 150)([]) == []

def test_factories_independence(sample_tracks):
    assert len(create_genre_filter("Rock")(sample_tracks)) == 2
    assert len(create_genre_filter("Pop")(sample_tracks)) == 1

def test_create_pipeline_applies_in_order(sample_tracks):
    fn = create_pipeline([create_genre_filter("Rock"), create_duration_filter(200)])
    res = fn(sample_tracks)
    assert len(res) == 1 and res[0]["title"] == "Track A"
