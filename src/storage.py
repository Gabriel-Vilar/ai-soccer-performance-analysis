import json
from pathlib import Path

import pandas as pd

from src.models import Player, PLAYER_FIELDS, addplayer, removeplayer


# ---------- JSON ----------

def save_players(list_, filename):
    filename = Path(filename)
    filename.parent.mkdir(parents=True, exist_ok=True)
    list2 = [player.to_dict() for player in list_]
    with open(filename, 'w', encoding='utf8') as file_:
        json.dump(list2, file_, ensure_ascii=False, indent=2)


def load_players(filename):
    filename = Path(filename)
    try:
        with open(filename, 'r', encoding='utf8') as file_:
            dict_players = json.load(file_)
            return [Player.from_dict(player) for player in dict_players]
    except FileNotFoundError:
        print(f'The file ({filename}) was not found. Starting with an empty list')
        return []
    except json.JSONDecodeError:
        print('File exists but the json format is corrupted')
        raise


# ---------- Top 50 table (CSV) ----------

def players_to_table(players) -> pd.DataFrame:
    """DataFrame with all the Player fields, in PLAYER_FIELDS order."""
    df = pd.DataFrame([p.to_dict() for p in players], columns=PLAYER_FIELDS)
    for col in ('Age', 'Overall', 'Pace', 'Stamina'):
        df[col] = pd.to_numeric(df[col], errors='coerce')
    return df


def save_players_csv(players, csv_path) -> None:
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    # float_format='%g' writes 91.0 as 91; missing values become empty cells
    players_to_table(players).to_csv(csv_path, index=False, encoding='utf-8-sig',
                                     float_format='%g')


def load_players_csv(csv_path) -> list:
    csv_path = Path(csv_path)
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f'The file ({csv_path}) was not found. Starting with an empty list')
        return []
    return [Player.from_dict(row) for row in df.to_dict(orient='records')]


# ---------- JSON + CSV kept in sync ----------

def save_players_and_csv(list_, json_path, csv_path) -> None:
    """Writes the same list to the JSON and to the CSV (same data, same headers)."""
    save_players(list_, json_path)
    save_players_csv(list_, csv_path)
    print(f'Saved {len(list_)} players to {Path(json_path).name} and {Path(csv_path).name}')


def sync_csv_from_json(json_path, csv_path) -> list:
    """Rebuilds the CSV from the JSON (useful after editing the JSON by hand)."""
    players = load_players(json_path)
    save_players_csv(players, csv_path)
    return players


def add_and_save(list_, json_path, csv_path, *new_players) -> None:
    """Adds players (skipping names already in the list) and updates JSON + CSV."""
    to_add = []
    for player in new_players:
        if player in list_ or player in to_add:
            print(f'Skipped (already in the list): {player.name}')
        else:
            to_add.append(player)
    addplayer(list_, *to_add)
    save_players_and_csv(list_, json_path, csv_path)


def remove_and_save(list_, json_path, csv_path, *names, exact: bool = True) -> None:
    """Removes players by name and updates JSON + CSV.
    exact=True matches the whole name (case-insensitive); exact=False uses the
    partial match of removeplayer(), which can remove several players."""
    before = len(list_)
    if exact:
        targets = {name.lower() for name in names}
        list_[:] = [p for p in list_ if p.name.lower() not in targets]
    else:
        removeplayer(list_, *names)
    print(f'Removed {before - len(list_)} player(s)')
    save_players_and_csv(list_, json_path, csv_path)