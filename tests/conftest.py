#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec 30 16:06:59 2026

@author: mat
"""

import pytest
import sqlite3
from datetime import date

from Gamer_s_Table.database import GameLog


@pytest.fixture
def log():
    """Create an isolated in-memory database for each test."""
    connection = sqlite3.connect(":memory:")
    game_log = GameLog(connection)

    yield game_log

    game_log.close()


@pytest.fixture
def sample_game(log):
    """Create a sample game."""
    return log.add_game("Catan", 0, 3, 4)


@pytest.fixture
def sample_player(log):
    """Create a sample player."""
    return log.add_player("Bob", "DaBuilder")


@pytest.fixture
def sample_session(log, sample_game, sample_player):
    """Create a sample session."""
    return log.add_session(
        sample_game.title,
        date(2027, 1, 6),
        sample_player.id
    )
