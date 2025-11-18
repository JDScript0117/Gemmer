from communication import *
from ioex import *
from process import *
from constants import *

os.chdir(os.path.dirname(os.path.abspath(__file__)))
colorThemeInit()

server = socket.socket()
host = socket.gethostname()
port = 8000

free_ports = list(range(8001, 9000))
database_port = 9000
waiting_players: dict[str, list[tuple[int, str]]] = {"Classic": []}
free_ports_lock = threading.Lock()
waiting_players_lock = threading.Lock()

runCode("database", (str(database_port), "userdata.txt"))

server.bind((host, port))

print("Host: " + host + ", Port: " + str(port))

server.listen(16)

def checkingWaitingSequence(server_port: int):
	
	while True:
	
		for gamemode, number_of_players in DICT_OF_NUMBER_OF_PLAYERS.items():
		
			with free_ports_lock:
				with waiting_players_lock:
				
					while len(waiting_players[gamemode]) >= number_of_players and len(free_ports):
						gameroom_port = free_ports[0]
						free_ports.pop(0)
						gameroom_args: (str) = (str(gameroom_port), str(server_port), str(database_port), gamemode)
						for _ in range(number_of_players):
							player = waiting_players[gamemode][0]
							waiting_players[gamemode].pop(0)
							gameroom_args = gameroom_args + (str(player[0]), player[1])
						runCode("gameroom", gameroom_args)
		
		time.sleep(10)
	
	return
	
check_waiting_sequence_thread = threading.Thread(target = checkingWaitingSequence, args = (port,), daemon = True)
check_waiting_sequence_thread.start()

while True:

	print("Free now")

	client, address = server.accept()
	mode = ask(client, "Mode?")
	
	print("New Client for " + mode + ", Host: " + address[0] + ", Port: " + str(address[1]))
	
	if mode == "NewPlayer":
		
		with free_ports_lock:
			if not len(free_ports):
				send(client, "There isn't any free port, please wait a moment and try again!")
			else:
				privateroom_port = free_ports[0]
				free_ports.pop(0)
				runCode("privateroom", (str(privateroom_port), str(port), str(database_port)))
				send(client, str(privateroom_port))
	
	elif mode == "NewPort":
		
		with free_ports_lock:
			if not len(free_ports):
				send(client, "-1")
			else:
				new_port = free_ports[0]
				free_ports.pop(0)
				send(client, str(new_port))
	
	elif mode == "FreePort":
		
		with free_ports_lock:
			free_port = ask(client, "Port?")
			free_ports.append(free_port)
	
	elif mode == "StartWaiting":
		
		with waiting_players_lock:
			gamemode = ask(client, "Gamemode?")
			public_port = int(ask(client, "Port?"))
			username = ask(client, "Username?")
			waiting_players[gamemode].append((public_port, username))
			send(client, "Accepted!")
	
	elif mode == "CancelWaiting":
		
		with waiting_players_lock:
			gamemode = ask(client, "Gamemode?")
			public_port = int(ask(client, "Port?"))
			username = ask(client, "Username?")
			if gamemode in waiting_players.keys() and (public_port, username) in waiting_players[gamemode]:
				waiting_players[gamemode].remove((public_port, username))
				send(client, "Accepted!")
			else:
				send(client, "You're not waiting for a game. Perhaps a game is starting.")
		
	client.close()

check_waiting_sequence_thread.join(timeout = 0.5)

exit(0)
