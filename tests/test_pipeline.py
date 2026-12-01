import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import unittest
from musiccli.pipeline import MusicPipeline
from musiccli.factories import create_duration_filter

class TestMusicPipeline(unittest.TestCase):
    def test_pipeline_process_and_len(self):
        pipe = MusicPipeline([create_duration_filter(200)])
        self.assertEqual(len(pipe), 1)
        res = pipe.process([{"title": "A", "duration": 150}, {"title": "B", "duration": 250}], verbose=False)
        self.assertEqual(len(res), 1)
