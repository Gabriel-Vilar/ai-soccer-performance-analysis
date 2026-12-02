from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


def players_to_dataframe(players: list) -> pd.DataFrame:
    dict_list = [player.to_dict() for player in players]
    df = pd.DataFrame(dict_list)
    df['Category'] = df['Age'].apply(lambda x: 'Young' if x < 30 else 'Experienced')
    return df


def print_summary(df: pd.DataFrame) -> None:
    print(df.head())
    print(df.describe())
    print(df['Age'].mean())

    midfielders = df[df['Position'] == 'Attacking Midfielder']
    print(midfielders)
    print(df)

    count = df['Position'].value_counts()
    print(count)
    print()

    mean_age_per_position = df.groupby('Position')['Age'].mean()
    print(mean_age_per_position)

    ordered_by_age = df.sort_values('Age', ascending=False).head(3)
    print(ordered_by_age)


def plot_player_ages(df: pd.DataFrame, output_dir: Path, show: bool = True) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 5))
    colors = ['red' if cat == 'Experienced' else 'steelblue' for cat in df['Category']]
    plt.bar(df['Name'], df['Age'], color=colors)
    plt.title("Player's age")
    plt.xlabel('Player')
    plt.ylabel('Age')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(output_dir / "player's_age.png")
    if show:
        plt.show()
    plt.close()


def plot_players_per_position(df: pd.DataFrame, output_dir: Path, show: bool = True,
                              filename: str = 'players_per_position.png') -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    count = df['Position'].value_counts()
    plt.figure(figsize=(max(8, 0.6 * len(count)), 5))
    plt.bar(count.index, count.values, color='steelblue')  # type: ignore
    plt.title('Number of players per position')
    plt.xlabel('Position')
    plt.ylabel('Number of players')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(output_dir / filename)
    if show:
        plt.show()
    plt.close()


# ---------- ranking by overall ----------

def sort_by_overall(df: pd.DataFrame) -> pd.DataFrame:
    """Highest overall first (ties keep their original order)."""
    return df.sort_values('Overall', ascending=False, kind='mergesort').reset_index(drop=True)


def print_top_table(df: pd.DataFrame) -> None:
    ranked = sort_by_overall(df)
    ranked.index = ranked.index + 1
    ranked.index.name = 'Rank'
    with pd.option_context('display.max_rows', None, 'display.width', 200):
        print(ranked.to_string())


def print_overall_by_position(df: pd.DataFrame) -> None:
    pos_col = 'Position' if 'Position' in df.columns else 'position'
    ovr_col = 'Overall' if 'Overall' in df.columns else 'overall'

    table = (
        df.groupby(pos_col)[[ovr_col]]
        .agg(players=('count'), mean_overall=('mean'))
        .round(1)
        .sort_values(by=['mean_overall', 'players'], ascending=[False, False])
    )
    print()
    print(table)


def _short_label(text: str, max_len: int = 28) -> str:
    return text if len(text) <= max_len else text[:max_len - 1] + '…'


def plot_overall_ranking(df: pd.DataFrame, output_dir: Path, show: bool = True,
                         filename: str = 'top_players_overall.png') -> None:
    """Horizontal bars, highest overall at the top. Height grows with the number of players."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ranked = sort_by_overall(df)
    n = len(ranked)
    labels = [f'{i}. {_short_label(name)}' for i, name in enumerate(ranked['Name'], start=1)]

    fig, ax = plt.subplots(figsize=(11, max(6, 0.32 * n + 2)))
    bars = ax.barh(labels, ranked['Overall'], color='steelblue')
    ax.invert_yaxis()  # first row (highest overall) at the top

    left = max(0, ranked['Overall'].min() - 3)
    ax.set_xlim(left, ranked['Overall'].max() + 2)
    ax.bar_label(bars, padding=3, fontsize=8)
    ax.tick_params(axis='y', labelsize=8)
    ax.set_title(f'Top {n} players by overall')
    ax.set_xlabel(f'Overall (axis starts at {left:.0f})')
    fig.tight_layout()
    fig.savefig(output_dir / filename, dpi=150)
    if show:
        plt.show()
    plt.close(fig)