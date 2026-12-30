#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec 30 16:35:58 2026

@author: mat
"""

import pytest
from datetime import date

from Gamer_s_Table import models




def test_add_game(log):
    game = log.add_game("Catan", 0, 3, 4)

    assert game.id is not None
    assert game.title == "Catan"
    assert game.min_age == 0
    assert game.min_player == 3
    assert game.max_player == 4


def test_add_duplicate_game(log, sample_game):
    with pytest.raises(models.GameAlreadyExistsError):
        log.add_game("Catan", 0, 3, 4)


def test_get_game(log, sample_game):
    game = log.get_game("Catan")

    assert game.id == sample_game.id
    assert game.title == "Catan"


def test_get_missing_game(log):
    with pytest.raises(models.GameNotFoundError):
        log.get_game("Monopoly")




def test_add_player(log):
    player = log.add_player("Bob", "DaBuilder")

    assert player.id is not None
    assert player.first_name == "Bob"
    assert player.last_name == "DaBuilder"


def test_add_duplicate_player(log, sample_player):
    with pytest.raises(models.PlayerAlreadyExistsError):
        log.add_player("Bob", "DaBuilder")


def test_add_player_same_first_name(log):
    player1 = log.add_player("Bob", "Smith")
    player2 = log.add_player("Bob", "Johnson")

    assert player1.id != player2.id


def test_add_player_same_last_name(log):
    player1 = log.add_player("Bob", "Smith")
    player2 = log.add_player("Alice", "Smith")

    assert player1.id != player2.id


def test_get_player(log, sample_player):
    player = log.get_player("Bob", "DaBuilder")

    assert player.id == sample_player.id
    assert player.first_name == "Bob"
    assert player.last_name == "DaBuilder"


def test_get_missing_player(log):
    with pytest.raises(models.PlayerNotFoundError):
        log.get_player("Unknown", "Player")



def test_add_session(log, sample_game, sample_player):
    session = log.add_session(
        "Catan",
        date(2027, 1, 6),
        sample_player.id
    )

    assert session.id is not None
    assert session.game_name == "Catan"
    assert session.day == date(2027, 1, 6)
    assert session.creator == "Bob DaBuilder"
    assert session.nb_player == 1


def test_add_duplicate_session(log, sample_session, sample_player):
    with pytest.raises(models.SessionAlreadyExistsError):
        log.add_session(
            "Catan",
            date(2027, 1, 6),
            sample_player.id
        )


def test_get_sessions(log, sample_session):
    sessions = log.get_sessions("Catan")

    assert len(sessions) == 1
    assert sessions[0].id == sample_session.id


def test_get_sessions_by_date(log, sample_session):
    sessions = log.get_sessions("Catan", "2027/01/06")

    assert len(sessions) == 1
    assert sessions[0].day == "2027-01-06"


def test_get_sessions_wrong_date(log, sample_session):
    with pytest.raises(models.SessionNotFoundError):
        log.get_sessions("Catan", "2027/01/07")


def test_get_sessions_wrong_game(log, sample_session):
    with pytest.raises(models.SessionNotFoundError):
        log.get_sessions("Monopoly")



def test_join_session(log, sample_session, sample_player):
    second_player = log.add_player("Alice", "Smith")

    result = log.join_session(
        second_player.id,
        sample_session.id
    )

    assert result.player_id == second_player.id
    assert result.session_id == sample_session.id


def test_join_session_twice(log, sample_session, sample_player):
    with pytest.raises(models.AlreadyInSessionError):
        log.join_session(
            sample_player.id,
            sample_session.id
        )


def test_get_player_list(log, sample_session, sample_player):
    players = log.get_player_list(sample_session.id)

    assert len(players) == 1
    assert players[0].first_name == "Bob"
    assert players[0].last_name == "DaBuilder"


def test_join_full_session(log, sample_player):
    # Create a game that allows only two players.
    log.add_game("Chess", 0, 2, 2)

    # The creator already occupies one place.
    session = log.add_session(
        "Chess",
        date(2027, 2, 1),
        sample_player.id
    )

    second_player = log.add_player("Alice", "Smith")
    third_player = log.add_player("John", "Doe")

    # Second player should successfully join.
    log.join_session(second_player.id, session.id)

    # Third player should be rejected.
    with pytest.raises(models.SessionFullError):
        log.join_session(third_player.id, session.id)

    # Check that the rejected player was not inserted.
    players = log.get_player_list(session.id)

    assert len(players) == 2
    assert all(player.id != third_player.id for player in players)