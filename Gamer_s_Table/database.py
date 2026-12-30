#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 11:45:39 2026

@author: mat
"""
"""Exercise 3, a worked example: a reading log with two tables, books and sessions."""
import sqlite3
from datetime import date
from . import models

SCHEMA = """
CREATE TABLE IF NOT EXISTS game (
id INTEGER PRIMARY KEY,
title TEXT NOT NULL UNIQUE,
min_age INTEGER DEFAULT 0,
min_player INTEGER,
max_player INTEGER,
UNIQUE (title, min_age, min_player, max_player)
);
CREATE TABLE IF NOT EXISTS session(
id INTEGER PRIMARY KEY,
game_id INTEGER NOT NULL REFERENCES game (id),
day TEXT NOT NULL,                -- ISO date, 'YYYY-MM-DD'
creator TEXT NOT NULL,
nb_player INTEGER NOT NULL DEFAULT 1,
UNIQUE (game_id, day)
);
CREATE TABLE IF NOT EXISTS player (
id INTEGER PRIMARY KEY,
first_name TEXT NOT NULL,
last_name TEXT NOT NULL,
UNIQUE (first_name, last_name)
);
CREATE TABLE IF NOT EXISTS playersession (
id INTEGER PRIMARY KEY,
player_id INTEGER NOT NULL REFERENCES player (id),
session_id INTEGER NOT NULL REFERENCES session (id),
UNIQUE (player_id, session_id)
);
CREATE TRIGGER IF NOT EXISTS check_player_number
BEFORE UPDATE ON session
FOR EACH ROW
WHEN NEW.nb_player > (SELECT max_player FROM game WHERE id = NEW.game_id)
BEGIN
SELECT RAISE (ABORT, 'The session is already full');
END;

"""


class GameLog:   
    """Owns a connection to a reading-log database."""
    def __init__(self, connection):
        self._connection = connection
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.executescript(SCHEMA)
        
        
    def add_game(self, title, min_age, min_player, max_player):
        """Insert a game and return it, with its new id."""
        try:
            with self._connection:
                cursor = self._connection.execute(
                "INSERT INTO game (title, min_age, min_player, max_player) VALUES (?, ?, ?, ?)",
                (title, min_age, min_player, max_player))
                return models.Game(cursor.lastrowid, title, min_age, min_player, max_player)
        except sqlite3.IntegrityError:
            raise models.GameAlreadyExistsError(f"{title} already in the database")
            
            
    def get_game(self, game_name):
        """Return the game with this , or raise GameNotFoundError."""
        row = self._connection.execute(
            "SELECT id, title, min_age, min_player, max_player FROM game WHERE title = ?", (game_name,)).fetchone()
        if row is None:
            raise models.GameNotFoundError(f"There is no game named {game_name} in the database.")
        return models.Game(*row)
    
    
    #def log(self, game_id, day=None):
     #   """Record that said game has been played on a day  by x players(default_today)."""
      #  self.get_game(game_id) # raises if there is no gamee of that name
       # day = day or date.today()
        #"with self._connection:
         #   self._connection.execute(
          #  "INSERT INTO session (game_id, day) VALUES (?, ?)",
     #   (game_id, day.isoformat()))
     
     
    def add_player(self, first_name, last_name):
        """Insert a player and return it, with its new id."""
        try:
            with self._connection:
                cursor = self._connection.execute(
                "INSERT INTO player (first_name, last_name) VALUES (?, ?)",
                (first_name, last_name))
                return models.Player(cursor.lastrowid, first_name, last_name)
        except sqlite3.IntegrityError:
            raise models.PlayerAlreadyExistsError(f"{first_name} {last_name},  already in the database")
            
        
    def get_player(self, first_name, last_name):
        """Return the player with this first and last name, or raise PlayerNotFoundError."""
        match((first_name, last_name)):
            case (_,_):
                row = self._connection.execute(
                    "SELECT id, first_name, last_name FROM player WHERE first_name = ? and last_name = ?", (first_name, last_name)).fetchone()
                if row is None:
                    raise models.PlayerNotFoundError(f"There is no player named {first_name} {last_name} in the database.")
                return models.Player(*row)
    
    
    def get_player_list(self, session_id):
        """Return the player with this first and last name, or raise PlayerNotFoundError."""
        rows = self._connection.execute(
            "SELECT p.id, p.first_name, p.last_name FROM player p JOIN playersession ps ON p.id = ps.player_id JOIN session s ON ps.session_id = s.id WHERE session_id = ?", (session_id,)).fetchall()
        if rows is None:
            raise models.PlayerNotFoundError("There are no players for the session.")
        return[models.Player(*row) for row in rows]
    
    
    def get_sessions(self, game_name, day = None):
        """Return the future game sessions of raises SessionNotFoundError."""
        
        if day is None:
            rows = self._connection.execute(
                "SELECT s.id, g.title, s.day, s.creator, s.nb_player  FROM session s JOIN game g ON s.game_id = g.id WHERE g.title = ?", (game_name,)).fetchall()
        else :
            (Y, M, D) = day.split("/")
            rows = self._connection.execute(
                "SELECT s.id, g.title, s.day, s.creator, s.nb_player  FROM session s JOIN game g ON s.game_id = g.id WHERE g.title = ? AND day = ?", (game_name,date(int(Y), int(M), int(D)).isoformat())).fetchall()
        if not rows:
            raise models.SessionNotFoundError("There is no session found in the database.")
        return [models.Session(*row) for row in rows]
    
    
    def add_session(self, game_name, day, creator_id):
        """Create a session and automatically register its creator."""
    
        try:
            with self._connection:
                # Retrieve the creator
                player = self._connection.execute(
                    """
                    SELECT first_name, last_name
                    FROM player
                    WHERE id = ?
                    """,
                    (creator_id,)
                ).fetchone()
    
                if player is None:
                    raise models.PlayerNotFoundError(
                        "The session creator does not exist."
                    )
    
                # Create the session
                cursor = self._connection.execute(
                    """
                    INSERT INTO session (game_id, day, creator)
                    SELECT id, ?, ? FROM game WHERE title = ?
                    """,
                    (day.isoformat(), f"{player[0]} {player[1]}", game_name)
                )
    
                if cursor.rowcount == 0:
                    raise models.GameNotFoundError(
                        f"No game named {game_name} exists."
                    )
    
                session_id = cursor.lastrowid
    
                # Automatically register the creator
                self._connection.execute(
                    """
                    INSERT INTO playersession (player_id, session_id)
                    VALUES (?, ?)
                    """,
                    (creator_id, session_id)
                )
    
                return models.Session(
                    session_id,
                    game_name,
                    day,
                    f"{player[0]} {player[1]}",
                    1
                )
    
        except sqlite3.IntegrityError as e:
            raise models.SessionAlreadyExistsError(str(e))
                
                
    def join_session(self, player_id, session_id):
        """adds a player to an existing session"""
        try:
            with self._connection:  
                cursor = self._connection.execute(
                    "INSERT INTO playersession (player_id, session_id)  VALUES (?, ?);",
                    (player_id, session_id))
                try:
                    self._connection.execute("UPDATE session SET nb_player = nb_player + 1 WHERE id = ?;", (session_id,))
                except sqlite3.IntegrityError:
                    raise models.SessionFullError("The session is full")
            return models.SessionJoin(cursor.lastrowid, player_id, session_id) 
        except sqlite3.IntegrityError:
            raise models.AlreadyInSessionError("This player already entered this session")

        
            
        
    
    def close(self):
        """Close the connection."""
        self._connection.close()
        
if __name__ == "__main__":
    try:
        log = GameLog(sqlite3.connect("gametable.db"))
        Catan = log.add_game("Catan",0 , 4, 4)
        print(Catan)
    except models.GameAlreadyExistsError as e:
        print(f"Error : {e}")
    try:
        Bob = log.add_player("Bob", "DaBuilder")
        print(Bob)
    except models.PlayerAlreadyExistsError as e:
        print(f"Error : {e}")
    log.add_session("Catan", date(2027, 1, 6), "Bob")
    log._connection.commit()
    log.close()