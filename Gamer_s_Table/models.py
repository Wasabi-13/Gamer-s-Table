#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 13:46:46 2026

@author: mat
"""

from dataclasses import dataclass

class GameNotFoundError(Exception):
    """Raised when a game is not in the database."""
class PlayerNotFoundError(Exception):
    """Raised if a player is not found"""
class SessionNotFoundError(Exception):
    """Raised if a Session is not found"""
class GameAlreadyExistsError(Exception):
    """Raised if trying to add a game already in the database"""
class PlayerAlreadyExistsError(Exception):
    """Raised if trying to add a player already in the database"""
class SessionAlreadyExistsError(Exception):
    """Raised if trying to add a session already in the database"""
class AlreadyInSessionError(Exception):
    """Raised if trying to join a session you're already into"""
class SessionFullError(Exception):
    """the session you're trying to join is full"""


@dataclass
class Game:
    id: int
    title: str
    min_age: int
    min_player: int
    max_player: int

@dataclass
class Player:
    id: int
    first_name: str
    last_name:str

@dataclass
class Session:
    id: int
    game_name: str
    day: str
    creator: str
    nb_player: int
    
@dataclass
class SessionJoin:
    id: int
    player_id: int
    session_id: int
    
    
if __name__ == "__main__":
    print()