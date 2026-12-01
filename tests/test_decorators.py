import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import unittest
from musiccli.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def sample(x):
            return x + 1
        sample(1)
        sample(2)
        self.assertEqual(sample.call_count, 2)
    def test_retry_success_after_fail(self):
        attempts = {"n": 0}
        @retry(times=3)
        def flaky():
            attempts["n"] += 1
            if attempts["n"] < 2:
                raise ValueError("fail")
            return "ok"
        self.assertEqual(flaky(), "ok")
