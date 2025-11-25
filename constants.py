from typing import Final 

DICT_OF_NUMBER_OF_PLAYERS: Final[dict[str, int]] = {
	"Classic": 6
}
DICT_OF_NUMBER_OF_BAN_OCCUPATIONS: Final[dict[str, int]] = {
	"Classic": 4
}
DICT_OF_IDENTITIES: Final[dict[str, list[str]]] = {
	"Classic": ["Gemmer", "Spy", "Survivor", "Guard", "Guard", "Guard"]
}
DICT_OF_OCCUPATIONS: Final[dict[str, list[str]]] = {
	"Classic": ["King", "Knight", "Liar", "Doctor", "Trader", "Monk", "Collector", "Detective", "Sage", "Sorcerer", "Magician", "Psychopomp", "Judge", "Alcoholic"]
}
DICT_OF_NUMBER_OF_INITIAL_OCCUPATIONS_EACH_IDENTITY: Final[dict[str, dict[str, int]]] = {
	"Classic": {
		"Gemmer": 1,
		"Spy": 1,
		"Survivor": 1,
		"Guard": 1
	}
}
DICT_OF_NUMBER_OF_TIMES_OF_ABILITIES_EACH_OCCUPATION: Final[dict[str, dict[str, int]]] = {
	"Classic": {
		"King": 1,
		"Knight": -1,
		"Liar": 3,
		"Docter": 1,
		"Trader": -1,
		"Monk": -1,
		"Collector": -1,
		"Detective": -1,
		"Sage": -1,
		"Sorcerer": 1,
		"Magician": 1,
		"Psychopomp": -1,
		"Judge": 1,
		"Alcoholic": -1
	}
}
DICT_OF_NUMBER_OF_CARDS_EACH_TYPE: Final[dict[str, dict[str, int]]] = {
	"Classic": {
		"F-Place": 7,
		"F-Give": 8,
		"F-Rob": 11,
		"F-Trade": 11,
		"F-Shuffle": 3,
		"F-Eat": 5,
		"F-Hunt": 7,
		"F-Skip": 7,
		"F-Pardon": 17,
		"F-Noway": 4,
		"F-Shot": 8,
		"W-Best": 1,
		"W-Apple": 1,
		"W-Liquor": 1,
		"W-Good": 3,
		"W-Toxic": 8,
		"K-King": 1,
		"G-Gold": 1,
		"G-Common": 2,
		"G-Broken": 1,
		"G-Fake": 3
	}
}
DICT_OF_NUMBER_OF_INITIAL_CARDS_EACH_IDENTITY: Final[dict[str, dict[str, int]]] = {
	"Classic": {
		"Gemmer": 3,
		"Spy": 3,
		"Survivor": 3,
		"Guard": 3
	}
}
THINKING_TIME: float = 1.5
REACTING_TIME: float = 1.5
RATING_DIFF_FOR_WINNER: Final[dict[str, dict[str, int]]] = {
    "Classic": {
		"Gemmer": 5,
		"Spy": 5,
		"Survivor": 17,
		"Guard": 3
	}
}
RATING_DIFF_FOR_LOSER: Final[dict[str, dict[str, int]]] = {
    "Classic": {
		"Gemmer": -4,
		"Spy": -4,
		"Survivor": -1,
		"Guard": -3
	}
}
LEAVING_MESSAGE: Final[list[tuple[str, float]]] = [
    ("Goodbye!", 0.33),
    ("Have fun!", 0.33),
    ("Farewell!", 0.33),
    ("God buy!", 0.01),
]
