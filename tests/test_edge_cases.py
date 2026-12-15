import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pytest
from musiccli.factories import create_genre_filter, create_duration_filter, create_bpm_filter
from musiccli.analyzers import Playlist

def test_edge_case_missing_keys_in_dict():
    incomplete = [{"title": "Broken Track"}]
    assert create_genre_filter("Rock")(incomplete) == []
    assert create_duration_filter(200)(incomplete) == incomplete
    assert create_bpm_filter(100, 150)(incomplete) == []

def test_edge_case_single_element_playlist():
    pl = Playlist([{"title": "Solo", "genre": "Rock"}])
    assert len(pl) == 1 and "и ещё" not in str(pl)

def test_edge_case_all_or_none_pass_filter():
    tracks = [{"title": "A", "genre": "Rock", "duration": 150}, {"title": "B", "genre": "Rock", "duration": 180}]
    assert len(create_duration_filter(300)(tracks)) == 2
    assert create_genre_filter("Classical")(tracks) == []

def test_edge_case_invalid_input_raises_type_error():
    with pytest.raises(TypeError):
        create_genre_filter("Rock")(None)
