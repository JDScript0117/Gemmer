import time
from process import *
from communication import *
from constants import *

assert len(sys.argv) >= 5

gameroom = socket.socket()
host = socket.gethostname()
port = int(sys.argv[1])
server_port = int(sys.argv[2])
database_port = int(sys.argv[3])
gamemode = sys.argv[4]
number_of_players = DICT_OF_NUMBER_OF_PLAYERS[gamemode]

print("A gameroom on port " + str(port))

assert len(sys.argv) == 5 + 2 * number_of_players

gameroom.bind((host, port))

gameroom.listen(16)

public_ports: dict[str, int] = {}
for i in range(number_of_players):
	public_port = int(sys.argv[2 * i + 5])
	username = sys.argv[2 * i + 6]
	to_public = socket.socket()
	to_public.connect((host, public_port))
	answer(to_public, "Mode?", "StartGame")
	answer(to_public, "Port?", str(port))
	to_public.close()
	public_ports[username] = public_port

print("Finish sending game-starts to all rooms.")

players: dict[str, socket.socket] = {}
is_dead: dict[str, bool] = {}
for _ in range(number_of_players):
	player, address = gameroom.accept()
	username = ask(player, "Username?")
	players[username] = player
	is_dead[username] = False
	print("Connected to " + username + " successfully.")

print("Finish connecting to all players.")

chatroom_port = -1
while chatroom_port == -1:
	server = socket.socket()
	server.connect((host, server_port))
	answer(server, "Mode?", "NewPort")
	chatroom_port = int(recv(server))
	if chatroom_port == -1:
		time.sleep(10)

runCode("chatroom", (str(chatroom_port),))

for username, player in players.items():
	send(player, str(chatroom_port))

print("Finish sending chatroom-port to all players.")

gamelogic_args: tuple[str, ...] = (str(port), gamemode)
for username, player in players.items():
	gamelogic_args = gamelogic_args + (username,)
runCode("gamelogic", gamelogic_args)
gamelogic, _ = gameroom.accept()

while True:

	mode = ask(gamelogic, "Mode?")

	if mode == "Mode-EndGame":
		break

	elif mode == "Mode-Print":
		username = ask(gamelogic, "Username?")
		send(players[username], "Mode-Print")
		send(players[username], ask(gamelogic, "Message?"))

	elif mode == "Mode-Command":
		username = ask(gamelogic, "Username?")
		send(players[username], "Mode-Command")
		send(players[username], ask(gamelogic, "Command?"))

	elif mode == "Mode-Ask":
		username = ask(gamelogic, "Username?")
		send(players[username], "Mode-Ask")
		send(players[username], ask(gamelogic, "Question?"))
		send(players[username], ask(gamelogic, "Fail?"))
		sendDict(players[username], askDict(gamelogic))

	elif mode == "Mode-GetAnswer":
		username = ask(gamelogic, "Username?")
		send(players[username], "Mode-GetAnswer")
		send(gamelogic, ask(players[username], "Answer?"))

	elif mode == "Mode-React":
		username = ask(gamelogic, "Username?")
		send(players[username], "Mode-React")
		send(players[username], ask(gamelogic, "Question?"))
		send(players[username], ask(gamelogic, "Fail?"))
		sendDict(players[username], askDict(gamelogic))
		send(players[username], ask(gamelogic, "Time?"))

	elif mode == "Mode-GetReaction":
		username = ask(gamelogic, "Username?")
		send(players[username], "Mode-GetReaction")
		send(gamelogic, ask(players[username], "Time?"))
		send(gamelogic, ask(players[username], "Reaction?"))

	elif mode == "Mode-Die":
		username = ask(gamelogic, "Username?")
		is_dead[username] = True
		chatroom = socket.socket()
		chatroom.connect((host, chatroom_port))
		answer(chatroom, "Mode?", "BanPlayer")
		answer(chatroom, "Username?", username)
		chatroom.close()
	
	else:
		print(mode)
		sys.exit(1)

print("The game ends.")

rating_diff = askDict(gamelogic)
gamelogic.close()

for username, diff in rating_diff.items():
	database = socket.socket()
	database.connect((host, database_port))
	answer(database, "Mode?", "UpdateRating")
	answer(database, "Username?", username)
	answer(database, "Diff?", diff)
	database.close()

for username, public_port in public_ports.items():
	to_public = socket.socket()
	to_public.connect((host, public_port))
	answer(to_public, "Mode?", "EndGame")
	to_public.close()

print("Finish sending game-ends to all rooms.")

for username, player in players.items():
	send(player, "Mode-EndGame")
	player.close()

print("Finish close the connection to all players.")

chatroom = socket.socket()
chatroom.connect((host, chatroom_port))
answer(chatroom, "Mode?", "EndGame")
chatroom.close()

server = socket.socket()
server.connect((host, server_port))
answer(server, "Mode?", "FreePort")
answer(server, "Port?", str(chatroom_port))
server.close()

server = socket.socket()
server.connect((host, server_port))
answer(server, "Mode?", "FreePort")
answer(server, "Port?", str(port))
server.close()

exit(0)
