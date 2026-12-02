from pathlib import Path

import cv2

from src.models import addplayer
from src.storage import save_players
from src.analysis import (plot_players_per_position, print_top_table,
                          print_overall_by_position, plot_overall_ranking)
from src.video_utils import get_video_info, read_frames, save_frame, VideoWriter
from src.data_sources import load_top_players_by_overall

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'data'
CSV_FC26 = DATA_DIR / 'ea_fc26_players.csv'
VIDEO = ROOT / 'videos' / 'match.mp4'


def run_top50_fc26(show: bool = True):
    if not CSV_FC26.exists():
        print(f'\nFC 26 file not found at {CSV_FC26}. Skipping the Top 50 flow.')
        return

    top_50, top_df = load_top_players_by_overall(CSV_FC26, top_n=50)

    players_list = []
    addplayer(players_list, *top_50)

    # Player has no "overall", so the JSON keeps name/age/position;
    # the CSV keeps the overall too.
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

    # first frame, to check the video was read correctly
    for idx, frame in read_frames(VIDEO):
        save_frame(frame, DATA_DIR / 'first_frame.png')
        break

    # copies the first 100 frames with a label (tests reading + writing)
    with VideoWriter(DATA_DIR / 'test_out.mp4', info.fps, (info.width, info.height)) as out:
        for idx, frame in read_frames(VIDEO):
            if idx >= 100:
                break
            cv2.putText(frame, f'frame {idx}', (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            out.write(frame)


def run_tracking_demo(max_frames: int = 300):
    try:
        from src.detection import track_video
    except ImportError as exc:
        print(f'\nTracking skipped ({exc}). Check that src/detection.py exists '
              'and that ultralytics is installed.')
        return

    df = track_video(VIDEO,
                     DATA_DIR / 'tracked.mp4',
                     DATA_DIR / 'tracking.csv',
                     max_frames=max_frames)
    if not df.empty:
        print(df.groupby('class')['track_id'].nunique())


def run_video_pipeline():
    if not VIDEO.exists():
        print(f'\nVideo not found at {VIDEO}. Put a clip there to run the video steps.')
        return
    run_video_demo()
    run_tracking_demo()


if __name__ == '__main__':
    run_top50_fc26()
    run_video_pipeline()