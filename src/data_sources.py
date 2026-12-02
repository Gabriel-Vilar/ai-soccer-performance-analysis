import warnings
from pathlib import Path

import pandas as pd

from src.models import Player
from src.storage import players_to_table

MIN_AGE = 16

NAME_CANDIDATES = ['short_name', 'name', 'player_name', 'long_name', 'full_name', 'player']
AGE_CANDIDATES = ['age']
DOB_CANDIDATES = ['dob', 'date_of_birth', 'birth_date', 'birthdate']
POSITION_CANDIDATES = ['player_positions', 'positions', 'position', 'best_position',
                       'primary_position', 'pos']
OVERALL_CANDIDATES = ['overall', 'overallrating', 'overall_rating', 'ovr',
                      'overall_score', 'rating']

# optional columns: (label, candidate names in the raw file, numeric?)
EXTRA_COLUMNS_SPEC = [
    ('Club', ['team', 'club', 'club_name', 'team_name'], False),
    ('Nationality', ['nationality', 'country', 'nation'], False),
    ('Pace', ['pac', 'pace'], True),
    ('Stamina', ['stamina', 'sta'], True),
]


def _normalize(col) -> str:
    return str(col).strip().lower().replace(' ', '_').replace('-', '_')


def _read_table(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f'File not found: {path}')
    if path.suffix.lower() in ('.xlsx', '.xls'):
        return pd.read_excel(path)
    try:
        return pd.read_csv(path, low_memory=False)
    except UnicodeDecodeError:
        return pd.read_csv(path, low_memory=False, encoding='latin-1')


def find_column(df: pd.DataFrame, candidates: list[str], label: str, required: bool = True):
    """Returns the real column name that matches one of the candidates (case/space insensitive)."""
    normalized = {_normalize(c): c for c in df.columns}
    for cand in candidates:
        if cand in normalized:
            return normalized[cand]
    if required:
        raise KeyError(f'Could not find the {label} column. Tried: {candidates}.\n'
                       f'Columns in the file: {list(df.columns)}')
    return None


def _clean_text(series: pd.Series) -> pd.Series:
    return series.fillna('').astype(str).str.strip()


def _build_names(df: pd.DataFrame, name_col: str | None) -> tuple[pd.Series, str]:
    """Uses a single name column if given/found; otherwise commonName, else firstName + lastName."""
    if name_col:
        return _clean_text(df[name_col]), name_col

    single = find_column(df, NAME_CANDIDATES, 'name', required=False)
    if single:
        return _clean_text(df[single]), single

    common = find_column(df, ['commonname', 'common_name'], 'common name', required=False)
    first = find_column(df, ['firstname', 'first_name'], 'first name', required=False)
    last = find_column(df, ['lastname', 'last_name'], 'last name', required=False)
    if not (common or first or last):
        raise KeyError('Could not find any name column '
                       '(tried single, common, first and last names).\n'
                       f'Columns in the file: {list(df.columns)}')

    full = pd.Series('', index=df.index)
    if first:
        full = _clean_text(df[first])
    if last:
        full = (full + ' ' + _clean_text(df[last])).str.strip()

    if common:
        c = _clean_text(df[common])
        names = c.where(c != '', full)   # commonName when filled, otherwise first + last
    else:
        names = full

    used = ' / '.join(x for x in (common, first, last) if x)
    return names, used


def _parse_dates(series: pd.Series) -> pd.Series:
    """Parses dates. Uses the known month/day/year format first; falls back to inference."""
    parsed = pd.to_datetime(series, errors='coerce', format='%m/%d/%Y %H:%M')

    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        if parsed.isna().any():   # rows in another format (e.g. without time)
            parsed = parsed.fillna(pd.to_datetime(series, errors='coerce'))
        if parsed.isna().mean() > 0.5:   # still mostly failing: maybe day-first
            day_first = pd.to_datetime(series, errors='coerce', dayfirst=True)
            if day_first.isna().sum() < parsed.isna().sum():
                parsed = day_first
    return parsed


def load_top_players_by_overall(csv_path: str | Path,
                                top_n: int = 50,
                                name_col: str | None = None,
                                age_col: str | None = None,
                                position_col: str | None = None,
                                overall_col: str | None = None
                                ) -> tuple[list[Player], pd.DataFrame]:
    """Returns (players, table) for the top_n players by overall (descending).

    - players: Player objects with name, age, position, overall and, when the file has
      them, club, nationality, league, pace and stamina.
    - table: DataFrame built from those same Player objects (same data as the CSV/JSON).
    Column names are detected automatically; pass *_col to force one.
    """
    df = _read_table(csv_path)

    names, name_used = _build_names(df, name_col)
    position_col = position_col or find_column(df, POSITION_CANDIDATES, 'position')
    overall_col = overall_col or find_column(df, OVERALL_CANDIDATES, 'overall')
    age_col = age_col or find_column(df, AGE_CANDIDATES, 'age', required=False)

    if age_col:
        ages = pd.to_numeric(df[age_col], errors='coerce')
        age_used = age_col
    else:
        dob_col = find_column(df, DOB_CANDIDATES, 'age (or date of birth)')
        dob = _parse_dates(df[dob_col])
        ages = (pd.Timestamp.today() - dob).dt.days // 365.25
        age_used = f'{dob_col} (converted to age)'

    positions = (df[position_col].fillna('').astype(str)
                 .str.split(r'[,/]', regex=True).str[0].str.strip()
                 .replace('', 'Unknown'))

    table = pd.DataFrame({
        'Name': names,
        'Age': ages,
        'Position': positions,
        'Overall': pd.to_numeric(df[overall_col], errors='coerce'),
    })

    # optional extras: added before filtering so they follow the same rows
    found, missing = {}, []
    for label, candidates, numeric in EXTRA_COLUMNS_SPEC:
        real = find_column(df, candidates, label.lower(), required=False)
        if real is None:
            missing.append(label)
            continue
        found[label] = real
        table[label] = pd.to_numeric(df[real], errors='coerce') if numeric else _clean_text(df[real])

    # keep only rows that Player accepts: valid numbers, non-empty name, age >= 16
    table = table.dropna(subset=['Age', 'Overall'])
    table = table[(table['Name'] != '') & (table['Age'] >= MIN_AGE)].copy()
    table['Age'] = table['Age'].astype(int)

    table = table.sort_values('Overall', ascending=False, kind='mergesort')
    table = table.drop_duplicates(subset=['Name', 'Age', 'Position'], keep='first')
    table = table.head(top_n).reset_index(drop=True)

    players = []
    for _, row in table.iterrows():
        try:
            players.append(Player(row['Name'], row['Age'], row['Position'],
                                  overall=row['Overall'],
                                  club=row.get('Club'),
                                  nationality=row.get('Nationality'),
                                  pace=row.get('Pace'),
                                  stamina=row.get('Stamina')))
        except ValueError as exc:
            print(f'Skipped {row["Name"]}: {exc}')

    print(f'Columns used -> name: {name_used} | age: {age_used} | '
          f'position: {position_col} | overall: {overall_col}')
    if found:
        print('Extra columns -> ' + ' | '.join(f'{k}: {v}' for k, v in found.items()))
    if missing:
        print(f'WARNING: not found in the dataset: {", ".join(missing)}')
    print(f'Top {len(players)} players by overall loaded')

    # the table is rebuilt from the Player objects, so it matches the JSON and CSV exactly
    return players, players_to_table(players)