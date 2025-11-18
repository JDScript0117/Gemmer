import sys
from logic import Game
from interact import *
from constants import *

assert len(sys.argv) >= 3

gameroom = socket.socket()
host = socket.gethostname()
port = int(sys.argv[1])
gameroom.connect((host, port))
gamemode = sys.argv[2]
number_of_players = DICT_OF_NUMBER_OF_PLAYERS[gamemode]

assert len(sys.argv) == 3 + number_of_players

usernames: list[str] = []
for i in range(number_of_players):
    usernames.append(sys.argv[3 + i])

game = Game(gameroom, "Classic", usernames)
rating_diff = game.run()

endGame(gameroom, rating_diff)
gameroom.close()

sys.exit(0)