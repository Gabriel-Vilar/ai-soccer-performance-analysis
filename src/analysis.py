from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator

NEUTRAL = '#9db1c7'     # grouped / "everything else"
HIGHLIGHT = '#e08a2c'   # orange: the highlighted item (meaning explained in each legend)
PRIMARY = '#4f7cac'     # main blue
TEXT_DARK = '#222222'
TEXT_MUTED = '#666666'


# ---------- helpers ----------

def _col(df: pd.DataFrame, name: str) -> str:
    """Returns the real column name, ignoring case (Overall/overall, Name/name)."""
    for c in df.columns:
        if str(c).strip().lower() == name.lower():
            return c
    raise KeyError(f"Column '{name}' not found (case-insensitive). "
                   f'Columns: {list(df.columns)}')


def _col_or_none(df: pd.DataFrame, name: str):
    try:
        return _col(df, name)
    except KeyError:
        return None


def _short_label(text: str, max_len: int = 28) -> str:
    return text if len(text) <= max_len else text[:max_len - 1] + '…'


def _style_axes(ax, grid_axis: str = 'y') -> None:
    """Modern look: no top/right borders, light grid behind the bars."""
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color('#b5b5b5')
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, alpha=0.25, zorder=0)
    ax.tick_params(colors=TEXT_DARK)


def _set_title(ax, title: str, subtitle: str | None = None) -> None:
    ax.set_title(title, loc='left', fontsize=15, fontweight='bold',
                 color=TEXT_DARK, pad=26 if subtitle else 14)
    if subtitle:
        ax.annotate(subtitle, xy=(0, 1), xycoords='axes fraction',
                    xytext=(0, 6), textcoords='offset points',
                    ha='left', va='bottom', fontsize=9.5, color=TEXT_MUTED)


def _add_legend(fig, handles, bottom_inches: float = 0.7) -> None:
    """Color legend in a box centred BELOW the plot area, so it never covers
    bars, value labels, the title or the subtitle."""
    fig.tight_layout(rect=(0, bottom_inches / fig.get_figheight(), 1, 1))
    fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(0.5, 0.0),
               ncol=len(handles), frameon=True, framealpha=1, edgecolor='#d0d0d0',
               fontsize=9)


def _finish(fig, output_dir: Path, filename: str, show: bool) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    # bbox_inches='tight' guarantees no label or legend is cut at the image border
    fig.savefig(output_dir / filename, dpi=150, bbox_inches='tight',
                pad_inches=0.3, facecolor='white')
    if show:
        plt.show()
    plt.close(fig)


# ---------- tables (terminal) ----------

def players_to_dataframe(players: list) -> pd.DataFrame:
    dict_list = [player.to_dict() for player in players]
    df = pd.DataFrame(dict_list)
    df['Category'] = df['Age'].apply(lambda x: 'Young' if x < 30 else 'Experienced')
    return df


def print_summary(df: pd.DataFrame) -> None:
    print(df.head())
    print(df.describe())
    age, position = _col(df, 'age'), _col(df, 'position')
    print(df[age].mean())
    print(df[position].value_counts())
    print()
    print(df.groupby(position)[age].mean())
    print(df.sort_values(age, ascending=False).head(3))


def sort_by_overall(df: pd.DataFrame) -> pd.DataFrame:
    """Highest overall first (ties keep their original order). Works with Overall/overall."""
    overall = _col(df, 'overall')
    return df.sort_values(overall, ascending=False, kind='mergesort').reset_index(drop=True)


def print_top_table(df: pd.DataFrame) -> None:
    """Ranking table with every available column (nationality only appears here)."""
    ranked = sort_by_overall(df)
    wanted = ['name', 'age', 'position', 'overall', 'pace', 'stamina',
              'club', 'league', 'nationality']
    cols = [c for c in (_col_or_none(ranked, w) for w in wanted) if c is not None]
    ranked = ranked[cols].copy()
    for key in ('pace', 'stamina'):
        c = _col_or_none(ranked, key)
        if c is not None:
            ranked[c] = ranked[c].round(0).astype('Int64')
    for key in ('club', 'league', 'nationality'):
        c = _col_or_none(ranked, key)
        if c is not None:
            ranked[c] = ranked[c].fillna('-')
    ranked.index = ranked.index + 1
    ranked.index.name = 'Rank'
    with pd.option_context('display.max_rows', None, 'display.width', 250,
                           'display.max_columns', None):
        print(ranked.to_string())


def position_stats(df: pd.DataFrame) -> pd.DataFrame:
    """One row per position: players, mean/max overall, mean age and (if present) mean pace/stamina.
    Goalkeepers get no pace/stamina: those card attributes mean something else for them."""
    pos, overall, age = _col(df, 'position'), _col(df, 'overall'), _col(df, 'age')
    g = df.groupby(pos)
    stats = pd.DataFrame({
        'players': g[overall].count(),
        'mean_overall': g[overall].mean(),
        'max_overall': g[overall].max(),
        'mean_age': g[age].mean(),
    })
    is_gk = stats.index.astype(str).str.upper() == 'GK'
    for label, key in (('mean_pace', 'pace'), ('mean_stamina', 'stamina')):
        column = _col_or_none(df, key)
        if column is None:
            continue
        stats[label] = g[column].mean()
        stats.loc[is_gk, label] = np.nan
    return stats


def print_position_summary(df: pd.DataFrame) -> None:
    stats = position_stats(df).sort_values(['mean_overall', 'players'], ascending=False).round(1)
    overall, age = df[_col(df, 'overall')], df[_col(df, 'age')]
    print(f'\nTop {len(df)}: average overall {overall.mean():.1f} '
          f'(max {overall.max():.0f}), average age {age.mean():.1f}')
    print('\nMetrics by position (pace/stamina averages exclude goalkeepers):')
    with pd.option_context('display.width', 250, 'display.max_columns', None):
        print(stats)


def print_club_summary(df: pd.DataFrame, top_n: int = 8) -> None:
    club = _col_or_none(df, 'club')
    if club is None:
        return
    counts = (df[club].fillna('Unknown').astype(str).value_counts()
              .sort_index().sort_values(ascending=False, kind='mergesort'))
    print(f'\nClubs with the most players in the Top {len(df)}:')
    print(counts.head(top_n).to_string())


# ---------- charts ----------

def plot_overall_ranking(df: pd.DataFrame, output_dir: Path, show: bool = False,
                         filename: str = 'top_players_overall.png') -> None:
    """Compact chart: how many players have each overall value (highest overall on the left)."""
    overall = pd.to_numeric(df[_col(df, 'overall')], errors='coerce').dropna().astype(int)
    n = len(overall)
    high, low = int(overall.max()), int(overall.min())

    values = list(range(high, low - 1, -1))   # includes values with 0 players
    counts = overall.value_counts().reindex(values, fill_value=0)
    colors = [HIGHLIGHT if v == high else PRIMARY for v in values]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar([str(v) for v in values], list(counts.values), width=0.65,
                  color=colors, zorder=3)
    ax.bar_label(bars, padding=3, fontsize=10, color=TEXT_DARK)
    ax.set_ylim(0, counts.max() * 1.2)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel('Overall rating', fontsize=10, color=TEXT_MUTED)
    ax.set_ylabel('Players', fontsize=10, color=TEXT_MUTED)
    ax.tick_params(axis='x', labelsize=10.5, length=0)
    _style_axes(ax, 'y')
    _set_title(ax, f'Top {n} players: distribution by overall',
               f'EA FC 26 · overall from {low} to {high}')

    _add_legend(fig, [Patch(color=HIGHLIGHT, label=f'Highest overall value ({high})'),
                      Patch(color=PRIMARY, label='Other overall values')])
    _finish(fig, output_dir, filename, show)


def plot_players_per_position(df: pd.DataFrame, output_dir: Path, show: bool = False,
                              filename: str = 'players_per_position.png') -> None:
    count = df[_col(df, 'position')].value_counts()
    n = len(count)
    labels = [str(x) for x in count.index]
    rotate = n > 12 or max(len(x) for x in labels) > 6
    colors = [HIGHLIGHT if v == count.max() else PRIMARY for v in count.values]

    fig, ax = plt.subplots(figsize=(max(8.0, 0.65 * n + 3), 5.5))
    bars = ax.bar(labels, list(count.values), width=0.65, color=colors, zorder=3)
    ax.bar_label(bars, padding=3, fontsize=9, color=TEXT_DARK)
    ax.set_ylim(0, count.max() * 1.15)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylabel('Players', fontsize=10, color=TEXT_MUTED)
    ax.tick_params(axis='x', labelsize=9.5, length=0)
    plt.setp(ax.get_xticklabels(),
             rotation=45 if rotate else 0,
             ha='right' if rotate else 'center')
    _style_axes(ax, 'y')
    _set_title(ax, 'Players per position', f'{int(count.sum())} players')

    _add_legend(fig, [Patch(color=HIGHLIGHT, label='Most common position(s)'),
                      Patch(color=PRIMARY, label='Other positions')])
    _finish(fig, output_dir, filename, show)


def plot_player_ages(df: pd.DataFrame, output_dir: Path, show: bool = False,
                     filename: str = "player's_age.png") -> None:
    """Compact chart: number of players per age group (blue = under 30, orange = 30+)."""
    ages = pd.to_numeric(df[_col(df, 'age')], errors='coerce').dropna()
    n = len(ages)

    bins = [0, 19, 24, 29, 34, 200]
    labels = ['19 or less', '20–24', '25–29', '30–34', '35+']
    counts = (pd.cut(ages, bins=bins, labels=labels)
              .value_counts(sort=False)
              .reindex(labels, fill_value=0)
              .astype(int))
    colors = [PRIMARY, PRIMARY, PRIMARY, HIGHLIGHT, HIGHLIGHT]   # under 30 / 30+

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, list(counts.values), width=0.65, color=colors, zorder=3)
    ax.bar_label(bars, padding=3, fontsize=10, color=TEXT_DARK)
    ax.set_ylim(0, max(counts.max(), 1) * 1.2)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel('Age group', fontsize=10, color=TEXT_MUTED)
    ax.set_ylabel('Players', fontsize=10, color=TEXT_MUTED)
    ax.tick_params(axis='x', labelsize=10.5, length=0)
    _style_axes(ax, 'y')
    _set_title(ax, "Players' ages by group",
               f'{n} players · average age {ages.mean():.1f} · '
               f'{int((ages < 30).sum())} under 30, {int((ages >= 30).sum())} aged 30+')

    _add_legend(fig, [Patch(color=PRIMARY, label='Young (under 30)'),
                      Patch(color=HIGHLIGHT, label='Experienced (30 or older)')])
    _finish(fig, output_dir, filename, show)


def _plot_position_bars(stats, column, title, subtitle, xlabel, label_fn,
                        legend_labels, output_dir, filename, show, floor=0.0) -> None:
    """Horizontal bars per position; the first (highest) bar is highlighted."""
    data = stats.sort_values([column, 'players'], ascending=False)
    n = len(data)
    values = data[column].astype(float).tolist()

    fig, ax = plt.subplots(figsize=(9, max(4.8, 0.42 * n + 2.2)))
    colors = [HIGHLIGHT if i == 0 else PRIMARY for i in range(n)]
    bars = ax.barh(range(n), values, height=0.65, color=colors, zorder=3)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f'{pos} (n={int(c)})' for pos, c in zip(data.index, data['players'])],
                       fontsize=10)
    ax.invert_yaxis()
    ax.set_ylim(n - 0.4, -0.6)
    ax.bar_label(bars, labels=[label_fn(row) for _, row in data.iterrows()],
                 padding=4, fontsize=9, color=TEXT_DARK)

    top = max(values)
    ax.set_xlim(floor, top + (top - floor) * 0.3)   # room for the value labels
    ax.set_xlabel(xlabel, fontsize=10, color=TEXT_MUTED)
    ax.tick_params(axis='y', length=0)
    _style_axes(ax, 'x')
    _set_title(ax, title, subtitle)

    _add_legend(fig, [Patch(color=HIGHLIGHT, label=legend_labels[0]),
                      Patch(color=PRIMARY, label=legend_labels[1])])
    _finish(fig, output_dir, filename, show)


def plot_overall_by_position(df: pd.DataFrame, output_dir: Path, show: bool = False,
                             filename: str = 'top50_overall_by_position.png') -> None:
    stats = position_stats(df)
    floor = max(0.0, (float(stats['mean_overall'].min()) // 5) * 5 - 5)
    _plot_position_bars(
        stats, 'mean_overall',
        title='Average overall by position',
        subtitle=(f'Top {int(stats["players"].sum())} · label: average · max · '
                  f'axis starts at {floor:g}, not zero'),
        xlabel='Average overall',
        label_fn=lambda r: f'{r["mean_overall"]:.1f} · max {r["max_overall"]:.0f}',
        legend_labels=('Position with the highest average overall', 'Other positions'),
        output_dir=output_dir, filename=filename, show=show, floor=floor)


def plot_age_by_position(df: pd.DataFrame, output_dir: Path, show: bool = False,
                         filename: str = 'top50_age_by_position.png') -> None:
    stats = position_stats(df)
    _plot_position_bars(
        stats, 'mean_age',
        title='Average age by position',
        subtitle=f'Top {int(stats["players"].sum())} · n = players in that position',
        xlabel='Average age (years)',
        label_fn=lambda r: f'{r["mean_age"]:.1f}',
        legend_labels=('Oldest position on average', 'Other positions'),
        output_dir=output_dir, filename=filename, show=show, floor=0.0)


def plot_physical_by_position(df: pd.DataFrame, output_dir: Path, show: bool = False,
                              filename: str = 'top50_physical_by_position.png') -> None:
    """Average Pace and Stamina per position, side by side on the same 0-100 card scale."""
    stats = position_stats(df)
    series = [(c, name) for c, name in (('mean_pace', 'Pace'), ('mean_stamina', 'Stamina'))
              if c in stats.columns]
    if not series:
        print('Physical chart skipped: no Pace/Stamina columns in the data.')
        return
    stats = stats.dropna(subset=[c for c, _ in series], how='all')
    if stats.empty:
        print('Physical chart skipped: no pace/stamina values.')
        return
    stats = stats.sort_values(series[0][0], ascending=False)

    n = len(stats)
    x = np.arange(n)
    width = 0.38
    palette = (PRIMARY, HIGHLIGHT)
    fig, ax = plt.subplots(figsize=(max(9.0, 0.8 * n + 2.5), 5.5))
    for k, ((col, name), color) in enumerate(zip(series, palette)):
        vals = stats[col].astype(float)
        offset = (k - (len(series) - 1) / 2) * width
        bars = ax.bar(x + offset, vals.fillna(0), width=width * 0.95, color=color, zorder=3)
        ax.bar_label(bars, labels=[f'{v:.0f}' if pd.notna(v) else '' for v in vals],
                     padding=2, fontsize=8, color=TEXT_DARK)

    ax.set_xticks(x)
    ax.set_xticklabels([f'{p}\n(n={int(c)})' for p, c in zip(stats.index, stats['players'])],
                       fontsize=9.5)
    ax.set_ylim(0, 100)
    ax.set_ylabel('Average attribute (0–100)', fontsize=10, color=TEXT_MUTED)
    ax.tick_params(axis='x', length=0)
    _style_axes(ax, 'y')
    _set_title(ax, 'Pace and stamina by position',
               f'Top {len(df)} averages · both on the same 0–100 card scale · goalkeepers excluded')

    _add_legend(fig, [Patch(color=color, label=f'{name} (average)')
                      for (_, name), color in zip(series, palette)])
    _finish(fig, output_dir, filename, show)


def plot_club_concentration(df: pd.DataFrame, output_dir: Path, show: bool = False,
                            filename: str = 'top50_clubs.png', top_n: int = 6) -> None:
    """Clubs with the most players in the table; the remaining clubs are grouped as 'Others'."""
    club_col = _col_or_none(df, 'club')
    if club_col is None:
        print('Club chart skipped: no Club column in the data.')
        return

    clubs = df[club_col].fillna('').astype(str).str.strip().replace('', 'Unknown')
    # ties are broken alphabetically so the chart is reproducible
    counts = (clubs.value_counts().sort_index()
              .sort_values(ascending=False, kind='mergesort'))
    total = int(counts.sum())
    top, rest = counts.head(top_n), counts.iloc[top_n:]

    labels = [_short_label(str(c), 26) for c in top.index]
    values = [int(v) for v in top.values]
    best = max(values)
    colors = [HIGHLIGHT if v == best else PRIMARY for v in values]
    if len(rest) > 0:
        labels.append(f'Others ({len(rest)} clubs)')
        values.append(int(rest.sum()))
        colors.append(NEUTRAL)

    n = len(values)
    fig, ax = plt.subplots(figsize=(9, max(4.5, 0.5 * n + 2.2)))
    bars = ax.barh(range(n), values, height=0.65, color=colors, zorder=3)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=10)
    ax.invert_yaxis()
    ax.set_ylim(n - 0.4, -0.6)
    ax.bar_label(bars, labels=[f'{v} ({v / total:.0%})' for v in values],
                 padding=4, fontsize=9, color=TEXT_DARK)
    ax.set_xlim(0, max(values) * 1.3)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlabel(f'Players in the Top {total}', fontsize=10, color=TEXT_MUTED)
    ax.tick_params(axis='y', length=0)
    _style_axes(ax, 'x')
    _set_title(ax, f'Club concentration in the Top {total}',
               f'{top_n} clubs with the most players · the rest grouped as Others')

    handles = [Patch(color=HIGHLIGHT, label='Club(s) with the most players'),
               Patch(color=PRIMARY, label='Other top clubs')]
    if len(rest) > 0:
        handles.append(Patch(color=NEUTRAL, label='All remaining clubs (grouped)'))
    _add_legend(fig, handles)
    _finish(fig, output_dir, filename, show)