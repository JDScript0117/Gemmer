import sys
import time
import threading
from communication import *

assert len(sys.argv) == 4

privateroom = socket.socket()
host = socket.gethostname()
port = int(sys.argv[1])
server_port = int(sys.argv[2])
dabase_port = int(sys.argv[3])

privateroom.bind((host, port))

privateroom.listen(1)

client, address = privateroom.accept()

username = ""

while True:

	mode = ask(client, "Mode?")
	username = ask(client, "Username?")
	password = ask(client, "Password?")
	result = ""
	
	if mode == "Register":
		database = socket.socket()
		database.connect((host, dabase_port))
		answer(database, "Mode?", mode)
		answer(database, "Username?", username)
		result = recv(database)
		if result == "Accepted!":
			answer(database, "Password?", password)
		database.close()
	
	elif mode == "Login":
		database = socket.socket()
		database.connect((host, dabase_port))
		answer(database, "Mode?", mode)
		answer(database, "Username?", username)
		result = recv(database)
		if result == "Accepted!":
			answer(database, "Password?", password)
			result = recv(database)
		database.close()
	
	send(client, result)
	if result == "Accepted!":
		break

print("Username: " + username)

public_port = -1
while public_port == -1:
	server = socket.socket()
	server.connect((host, server_port))
	answer(server, "Mode?", "NewPort")
	public_port = int(recv(server))
	if public_port == -1:
		time.sleep(10)

waiting_mode = "None"
waiting_mode_lock = threading.Lock()

def listeningForOthers(public_port: int) -> None:

	gameroom_port = -1

	to_public = socket.socket()
	to_public.bind((host, public_port))
	to_public.listen(16)

	while True:
	
		public_client, public_address = to_public.accept()
		mode = ask(public_client, "Mode?")
		
		if mode == "GetGameroomPort":
			send(public_client, str(gameroom_port))
		
		elif mode == "StartGame":
			gameroom_port = ask(public_client, "Port?")
			with waiting_mode_lock:
				global waiting_mode
				waiting_mode = "None"
		
		elif mode == "EndGame":
			gameroom_port = -1
		
		public_client.close()
	
	return

public_thread = threading.Thread(target = listeningForOthers, args = (public_port,), daemon = True)
public_thread.start()
time.sleep(1) 
send(client, str(public_port))

while True:

	mode = ask(client, "Mode?")
	
	if mode == "GetPrefix":
		database = socket.socket()
		database.connect((host, dabase_port))
		answer(database, "Mode?", "GetPrefix")
		answer(database, "Username?", username)
		result = recv(database)
		database.close()
		send(client, result)
	
	elif mode == "IfIsPlaying":
		to_public = socket.socket()
		to_public.connect((host, public_port))
		answer(to_public, "Mode?", "GetGameroomPort")
		result = str(recv(to_public) != "-1")
		to_public.close()
		send(client, result)
	
	elif mode == "GetWaitingMode":
		with waiting_mode_lock:
			send(client, waiting_mode)
	
	elif mode == "Quit":
		break
	
	elif mode == "Play":
		gamemode = ask(client, "Gamemode?")
		server = socket.socket()
		server.connect((host, server_port))
		answer(server, "Mode?", "StartWaiting")
		answer(server, "Gamemode?", gamemode)
		answer(server, "Port?", str(public_port))
		answer(server, "Username?", username)
		result = recv(server)
		server.close()
		if result == "Accepted!":
			with waiting_mode_lock:
				waiting_mode = gamemode
		send(client, result)
	
	elif mode == "CancelWaiting":
		server = socket.socket()
		server.connect((host, server_port))
		answer(server, "Mode?", "CancelWaiting")
		answer(server, "Gamemode?", waiting_mode)
		answer(server, "Port?", str(public_port))
		answer(server, "Username?", username)
		result = recv(server)
		server.close()
		if result == "Accepted!":
			with waiting_mode_lock:
				waiting_mode = "None"
		send(client, result)

client.close()
public_thread.join(timeout = 5)
server = socket.socket()
server.connect((host, server_port))
answer(server, "Mode?", "FreePort")
answer(server, "Port?", str(port))
server.close()
server = socket.socket()
server.connect((host, server_port))
answer(server, "Mode?", "FreePort")
answer(server, "Port?", str(public_port))
server.close()
database = socket.socket()
database.connect((host, dabase_port))
answer(database, "Mode?", "FreeUser")
answer(database, "Username?", username)
database.close()

exit(0)
