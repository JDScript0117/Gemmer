import getpass
from process import *
from communication import *

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def clear_terminal() -> None:
	if os.name == "nt":
		os.system("cls")
	else:
		os.system("clear")
	return 

server = socket.socket()

server_host = input("Server's host: ")
while True:
	try:
		server_port = int(input("Server's port: "))
	except ValueError:
		print("Except an Integer", file = sys.stderr)
		continue
	break

server.settimeout(1.0)
try:
	server.connect((server_host, server_port))
except socket.gaierror:
	print("Invalid hostname", file = sys.stderr)
	sys.exit(1)
except socket.timeout:
	print("Timeout", file = sys.stderr)
	sys.exit(1)

clear_terminal()
print("Connect to the Server successfully")

answer(server, "Mode?", "NewPlayer")
result = recv(server)
try:
	print("Privateroom port:", int(result))
except ValueError:
	print(result, file = sys.stderr)
	sys.exit(1)

server.close()
privateroom = socket.socket()
privateroom_port = int(result)
privateroom.connect((server_host, privateroom_port))

username = ""

def getUntilInDict(string: str, fail: str, trans: dict[str, str]) -> str:
	result = input(string)
	while result not in trans:
		result = input(fail)
	return trans[result]

while True:
	mode = getUntilInDict(
		"To register or login?(R/L): ", "Invalid mode! To regester or login?(R/L): ",
		{"r": "Register", "R": "Register", "l": "Login", "L": "Login"}
	)
	username = input("Username(can't contain space like \"G E M\"): ")
	while not username:
		username = input("Username can't be empty! Username(can't contain space like \"G E M\"): ")
	password = getpass.getpass(prompt = "Password: ")
	while not password:
		password = getpass.getpass(prompt = "Password can't be empty! Password: ")
	if mode == "Register":
		while getpass.getpass(prompt = "Enter your password again to verify: ") != password:
			print("Password you entered in two times are different. Try again!")
			password = getpass.getpass(prompt = "Password: ")
	answer(privateroom, "Mode?", mode)
	answer(privateroom, "Username?", username)
	answer(privateroom, "Password?", password)
	result = recv(privateroom)
	print(result)
	if result == "Accepted!":
		break
		
clear_terminal()
print("Log in successfully")
public_port = int(recv(privateroom))

def waitingForGame(public_port: int) -> None:
	
	while True:
	
		to_public = socket.socket()
		to_public.connect((server_host, public_port))
		answer(to_public, "Mode?", "GetGameroomPort")
		gameroom_port = int(recv(to_public))
		to_public.close()
		
		if gameroom_port != -1:
			runCodeInNewWindowAndWaiting("game", (server_host, str(gameroom_port), username))
		
		time.sleep(10)

wating_for_game_thread = threading.Thread(target = waitingForGame, args = (public_port,), daemon = True)
wating_for_game_thread.start()

while True:

	answer(privateroom, "Mode?", "GetPrefix")
	print(recv(privateroom))

	answer(privateroom, "Mode?", "IfIsPlaying")
	is_playing = (recv(privateroom) == "True")
	if is_playing:
		time.sleep(10)
		clear_terminal()
		print("Playing a game...")
		continue

	answer(privateroom, "Mode?", "GetWaitingMode")
	waiting_mode = recv(privateroom)
	
	event = ""
	if waiting_mode != "None":
		event = getUntilInDict(
			"Waiting for a " + waiting_mode + " game...\nWhat do you wanna do?\nCancel waiting?(C): ",
			"Invalid event! Cancel waiting?(C):",
			{"c": "CancelWaiting", "C": "CancelWaiting"}
		)
	else:
		event = getUntilInDict(
			"What do you wanna do?\nTo quit or play a new game?(Q/P): ",
			"Invalid event! To quit or play a new game?(Q/P):",
			{"q": "Quit", "Q": "Quit", "p": "Play", "P": "Play"}
		)
	answer(privateroom, "Mode?", event)
		
	if event == "Quit":
		break
	
	elif event == "Play":
		answer(privateroom, "Gamemode?", getUntilInDict(
			"1. Classic: 3 Guards, 1 Gemmer, 1 Spy, 1 Surviver\nWhich mode do you wanna play?(1 to 1): ",
			"Invalid mode!\n1. Classic: 3 Guards, 1 Gemmer, 1 Spy, 1 Surviver\nWhich mode do you wanna play?(1 to 1): ",
			{"1": "Classic"}
		))
		clear_terminal()
		print(recv(privateroom))
	
	elif event == "CancelWaiting":
		clear_terminal()
		print(recv(privateroom))

wating_for_game_thread.join(timeout = 0.5)
clear_terminal()
privateroom.close()
print("Goodbye! We're looking forward to meeting you again!")

exit(0)
