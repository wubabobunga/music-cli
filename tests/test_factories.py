import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import unittest
from musiccli.factories import create_genre_filter, create_duration_filter, create_bpm_filter, create_pipeline

class TestFactories(unittest.TestCase):
    def setUp(self):
        self.tracks = [
            {"title": "A", "genre": "Rock", "duration": 180, "bpm": 120},
            {"title": "B", "genre": "Pop", "duration": 240, "bpm": 100},
        ]
    def test_genre_filter(self):
        self.assertEqual(len(create_genre_filter("rock")(self.tracks)), 1)
    def test_duration_filter(self):
        self.assertEqual(len(create_duration_filter(200)(self.tracks)), 1)
    def test_bpm_filter(self):
        self.assertEqual(create_bpm_filter(110, 130)(self.tracks)[0]["title"], "A")
    def test_composite_pipeline(self):
        p = create_pipeline([create_genre_filter("Rock"), create_duration_filter(200)])
        self.assertEqual(len(p(self.tracks)), 1)
