import math

MIN_AGE = 16

# column/key order shared by the JSON and the Top 50 CSV
PLAYER_FIELDS = ['Name', 'Age', 'Position', 'Overall', 'Club',
                 'Nationality', 'Pace', 'Stamina']


def clean_optional(value):
    """None for missing values (None, NaN, empty text); strips text."""
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


def _text(value):
    value = clean_optional(value)
    return None if value is None else str(value)


def _rating(value, label: str):
    """Optional 0-100 rating (overall, pace, stamina). None stays None."""
    value = clean_optional(value)
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f'Invalid {label}: {value!r}')
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f'Invalid {label}: {value!r} (must be a number)')
    if not 0 <= number <= 100:
        raise ValueError(f'Invalid {label}: {number:g} (must be between 0 and 100)')
    return int(number) if number.is_integer() else number


class Player():
    def __init__(self, name: str, age: int, position: str,
                 overall=None, club=None, nationality=None,
                 pace=None, stamina=None):
        self.name = name
        self.position = position
        self.age = age
        self.overall = overall
        self.club = _text(club)
        self.nationality = _text(nationality)
        self.pace = pace
        self.stamina = stamina

    def __repr__(self):
        text = (f'Name: {self.name}\n'
                f'Age: {self.age}\n'
                f'Position: {self.position}\n')
        for label, value in (('Overall', self.overall), ('Club', self.club),
                             ('Nationality', self.nationality),
                             ('Pace', self.pace), ('Stamina', self.stamina)):
            if value is not None:
                text += f'{label}: {value}\n'
        return text

    def __eq__(self, other):
        if not isinstance(other, Player):
            return NotImplemented

        return self.name.lower() == other.name.lower()

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, name2):
        if not isinstance(name2, str) or not name2.strip():
            raise ValueError('Invalid name, the player could not be created.')
        self._name = name2

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError(f'Invalid age ({value!r}), the player could not be created.')
        if value < MIN_AGE:
            raise ValueError('Invalid age, the following player could not be created:\n'
                             f'Name: {self.name}\n'
                             f'Age: {value}\n'
                             f'Position: {self.position}\n')
        self._age = value

    @property
    def overall(self):
        return self._overall

    @overall.setter
    def overall(self, value):
        self._overall = _rating(value, 'overall')

    @property
    def pace(self):
        return self._pace

    @pace.setter
    def pace(self, value):
        self._pace = _rating(value, 'pace')

    @property
    def stamina(self):
        return self._stamina

    @stamina.setter
    def stamina(self, value):
        self._stamina = _rating(value, 'stamina')

    def to_dict(self):
        return {
            'Name': self.name,
            'Age': self.age,
            'Position': self.position,
            'Overall': self.overall,
            'Club': self.club,
            'Nationality': self.nationality,
            'Pace': self.pace,
            'Stamina': self.stamina,
        }

    @classmethod
    def from_dict(cls, data: dict):
        d = {str(k).strip().lower(): v for k, v in data.items()}
        name = str(d.get('name') or '')
        age = int(d.get('age') or 0)
        position = str(d.get('position') or '')
        return cls(
            name,
            age,
            position,
            overall=d.get('overall'),
            club=d.get('club'),
            nationality=d.get('nationality'),
        )


def showplayers(list_: list):
    for player in list_:
        print(player)


def addplayer(list_: list, *args):
    list_.extend(args)


def findplayer(list_: list, name: str):
    found = [player for player in list_ if name.lower() in player.name.lower()]
    if not found:
        print('Player not found')
        return
    if len(found) > 1:
        print(f'Players found({len(found)}):\n')
    else:
        print('Player found:')
    for player in found:
        print(player)


def removeplayer(list_, *args):
    targets = [name.lower() for name in args]
    list_[:] = [
        player for player in list_
        if not any(target in player.name.lower() for target in targets)
    ]