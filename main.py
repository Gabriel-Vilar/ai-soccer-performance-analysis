from pathlib import Path

import cv2

from src.models import Player, showplayers, addplayer, findplayer
from src.storage import save_players, load_players
from src.analysis import (players_to_dataframe, print_summary,
                          plot_player_ages, plot_players_per_position,
                          print_top_table, print_overall_by_position,
                          plot_overall_ranking)
from src.video_utils import get_video_info, read_frames, save_frame, VideoWriter
from src.data_sources import load_top_players_by_overall

DATA_DIR = Path(__file__).resolve().parent / 'data'
PLAYERS_FILE = DATA_DIR / 'players.json'
VIDEO = Path(__file__).resolve().parent / 'videos' / 'match.mp4'


def run_players_demo():
    playerlist = []
    p1 = Player('Gabriel Vilar', 18, 'Attacking Midfielder')
    p2 = Player('Matheus Vilar', 18, 'Left Winger')
    p3 = Player('Cristiano Ronaldo', 41, 'Striker')
    p4 = Player('Lionel Messi', 39, 'Right Winger')
    p5 = Player('Neymar Jr', 34, 'Attacking Midfielder')

    addplayer(playerlist, p1, p2, p3, p4, p5)
    showplayers(playerlist)
    findplayer(playerlist, 'vilar')
    print(p1 == p2)

    save_players(playerlist, PLAYERS_FILE)
    print()
    loaded_players = load_players(PLAYERS_FILE)

    df = players_to_dataframe(loaded_players)
    print_summary(df)
    plot_player_ages(df, DATA_DIR)
    plot_players_per_position(df, DATA_DIR)


def run_top50_fc26(show: bool = True):
    csv_path = DATA_DIR / 'ea_fc26_players.csv'
    if not csv_path.exists():
        print(f'\nFC 26 file not found at {csv_path}. Skipping the Top 50 flow.')
        return

    top_50, top_df = load_top_players_by_overall(csv_path, top_n=50)

    players_list = []
    addplayer(players_list, *top_50)

    # Player has no "overall", so the JSON keeps only name/age/position;
    # the CSV below keeps the overall too.
    save_players(players_list, DATA_DIR / 'top50_fc26.json')
    top_df.to_csv(DATA_DIR / 'top50_fc26_overall.csv', index=False, encoding='utf-8-sig')

    print()
    print_top_table(top_df)
    print_overall_by_position(top_df)

    plot_overall_ranking(top_df, DATA_DIR, show=show)
    plot_players_per_position(top_df, DATA_DIR, show=show,
                              filename='top50_players_per_position.png')


def run_video_demo():
    info = get_video_info(VIDEO)
    print(info, f'-> {info.duration_seconds:.1f}s')

    # salva o primeiro frame pra conferir
    for idx, frame in read_frames(VIDEO):
        save_frame(frame, DATA_DIR / 'first_frame.png')
        break

    # copia os primeiros 100 frames com texto desenhado (testa leitura + escrita)
    with VideoWriter(DATA_DIR / 'test_out.mp4', info.fps, (info.width, info.height)) as out:
        for idx, frame in read_frames(VIDEO):
            if idx >= 100:
                break
            cv2.putText(frame, f'frame {idx}', (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            out.write(frame)


if __name__ == '__main__':
    run_players_demo()
    run_top50_fc26()

    if VIDEO.exists():
        run_video_demo()
    else:
        print(f'\nVideo not found at {VIDEO}. Put a test video there to run the OpenCV demo.')