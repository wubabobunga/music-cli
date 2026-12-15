import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest
from musiccli.pipeline import MusicPipeline
from musiccli.factories import create_genre_filter, create_duration_filter, create_bpm_filter

@pytest.fixture
def pipeline_tracks():
    return [
        {"title": "Track 1", "genre": "Rock", "duration": 180, "bpm": 120},
        {"title": "Track 2", "genre": "Rock", "duration": 250, "bpm": 130},
        {"title": "Track 3", "genre": "Pop", "duration": 170, "bpm": 110},
    ]

def test_pipeline_process_applies_filters_sequentially(pipeline_tracks):
    pipeline = MusicPipeline([create_genre_filter("Rock"), create_duration_filter(200)])
    result = pipeline.process(pipeline_tracks)
    assert len(result) == 1 and result[0]["title"] == "Track 1"

def test_pipeline_len_returns_filters_count():
    pipeline = MusicPipeline([
        create_genre_filter("Rock"),
        create_duration_filter(200),
        create_bpm_filter(100, 150),
    ])
    assert len(pipeline) == 3

def test_pipeline_iter_yields_filters():
    f1, f2 = create_genre_filter("Rock"), create_duration_filter(200)
    assert list(MusicPipeline([f1, f2])) == [f1, f2]
