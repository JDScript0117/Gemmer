import sys
import time
from process import *
from communication import *
from gamemodeconstants import *

assert len(sys.argv) >= 4

playroom = socket.socket()
host = socket.gethostname()
port = int(sys.argv[1])
server_port = int(sys.argv[2])
gamemode = sys.argv[3]
number_of_players = DICT_OF_NUMBER_OF_PLAYERS[gamemode]

print("A gameroom on port " + str(port))

assert len(sys.argv) == 4 + 2 * number_of_players

playroom.bind((host, port))

playroom.listen(16)

public_ports: dict[str, int] = {}
for i in range(number_of_players):
	public_port = int(sys.argv[2 * i + 4])
	username = sys.argv[2 * i + 5]
	to_public = socket.socket()
	to_public.connect((host, public_port))
	answer(to_public, "Mode?", "StartGame")
	answer(to_public, "Port?", str(port))
	to_public.close()
	public_ports[username] = public_port

print("Finish sending game-starts to all rooms.")

players: dict[str, socket.socket] = {}
for _ in range(number_of_players):
	player, address = playroom.accept()
	username = ask(player, "Username?")
	players[username] = player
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

runCode("chatroom", (chatroom_port))

time.sleep(30)

print("The game ends.")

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

server = socket.socket()
server.connect((host, server_port))
answer(server, "Mode?", "FreePort")
answer(server, "Port?", str(port))
server.close()

exit(0)
