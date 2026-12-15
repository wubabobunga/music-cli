import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import logging
import pytest
from musiccli.decorators import log_calls, count_calls, retry

def test_log_calls_logs_and_returns_result(caplog):
    @log_calls
    def multiply(a: int, b: int) -> int:
        return a * b

    with caplog.at_level(logging.DEBUG, logger="musiccli"):
        res = multiply(3, 4)

    assert res == 12
    assert "multiply" in caplog.text and "12" in caplog.text

def test_count_calls_increments_and_is_independent():
    @count_calls
    def f1():
        return 1

    @count_calls
    def f2():
        return 2

    f1(); f1(); f2()
    assert f1.call_count == 2 and f2.call_count == 1

def test_retry_succeeds_after_failures():
    attempts = 0

    @retry(times=3)
    def unstable():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise ValueError("fail")
        return "ok"

    assert unstable() == "ok" and attempts == 3

def test_retry_raises_exception_after_all_attempts():
    @retry(times=2)
    def broken():
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        broken()

def test_decorators_preserve_metadata_with_wraps():
    @log_calls
    @count_calls
    def documented():
        """Тестовый docstring."""
        pass

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Тестовый docstring."
