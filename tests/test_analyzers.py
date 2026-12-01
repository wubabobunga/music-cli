import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import unittest
from musiccli.analyzers import Playlist
from musiccli.factories import create_genre_filter

class TestPlaylist(unittest.TestCase):
    def test_playlist_call_and_history(self):
        pl = Playlist([{"title": "A", "genre": "Rock"}, {"title": "B", "genre": "Pop"}])
        pl(create_genre_filter("Rock"))
        self.assertEqual(len(pl), 1)
        self.assertEqual(pl.history(), ["genre_filter_Rock"])
