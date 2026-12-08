#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 14:21:46 2026

@author: mat
"""
from database import GameLog, sqlite3, models

def main():
    print("Welcome to the Gamer's Table")
    choice = "991"
    while int(choice) != 0 :
        choice = input("What do you want to do ? \n1) Add a player\n2) Add a game\n3) search for a session \n4) search for a game\n5) search a player\n6) get a report\n ")        
        match int(choice):
            case 0:
                print("goodbbyyyyeeee")
            case 1:
                new_first_name = input("\nwhat is their first name ?\n")
                new_last_name = input("\nand their last name ?")
                try:
                    log = GameLog(sqlite3.connect("gametable.db"))
                    player = log.add_player(new_first_name, new_last_name)
                    print(f"{player.first_name} {player.last_name} is added to the database\n\n")
                except models.PlayerAlreadyExistsError as e:
                    print(f"Error : {e}")
                finally:
                    log.close()

            case 2:
                name = input("\nwhat is the game's name ?")
                age = input("\nminimum age ?")
                min_plr = input("minimum amount of players ?")
                max_plr = input("max amount of players ?")
                try:
                    log = GameLog(sqlite3.connect("gametable.db"))
                    game = log.add_game(name, age, min_plr, max_plr)
                    print(f"{game.title} is added into the database\n\n")
                except models.GameAlreadyExistsError as e:
                    print(f"Error : {e}")
                finally:    
                    log.close()
                
            case 3:
                game_name = input("\nWhat game do you wanna play ?\n")
                log = GameLog(sqlite3.connect("gametable.db"))
                Sessions = log.get_sessions(game_name)
                log.close()
                print(f"{game_name} is being played on")
                for days in Sessions:
                    print(days.day)
                print("\n\n")
            case 4:
                game_name= input("\nwhat game are you looking for\n")
                try:
                    log = GameLog(sqlite3.connect("gametable.db"))
                    game = log.get_game(game_name)
                    print(f"{game.title} is in the database")
                except models.GameNotFoundError as e:
                    print(f"Error: {e}")
                finally:
                    log.close()
            case 5:
                first_name = input("\nfirst name ?\n")
                last_name = input("\nlast name ?\n")
                try:
                    log = GameLog(sqlite3.connect("gametable.db"))
                    game = log.get_player(first_name, last_name)
                    print(f"{game.title} is in the database")
                except models.GameNotFoundError as e:
                    print(f"Error: {e}")
                finally:
                    log.close()                
                
            case _:
                print("chose a correct possibility : just the number in fromt of your choice.")
        
if __name__ == "__main__":
    main()