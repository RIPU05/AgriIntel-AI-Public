"""The documented demonstration verifier accepts only the reviewed fictional fixture."""

import sqlite3

import pytest

from scripts.create_synthetic_demo import EXPECTED, verify_demo
from test_research_integration import _populate_four_domain


def test_competition_demo_counts_and_fictional_sources(tmp_path):
    path = _populate_four_domain(tmp_path / "synthetic-competition.sqlite3")
    assert verify_demo(path) == EXPECTED
    assert sum(EXPECTED.values()) == 268
    with sqlite3.connect(path) as connection:
        connection.execute("UPDATE sources SET original_url='https://official.example.org' WHERE id='synthetic_market_source'")
        connection.commit()
    with pytest.raises(RuntimeError, match="wholly fictional"):
        verify_demo(path)
