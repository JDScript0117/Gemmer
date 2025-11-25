import socket
import sys
import threading
import time
import hashlib
from communication import *

assert len(sys.argv) == 3

server = socket.socket()
host = socket.gethostname()
port = int(sys.argv[1])
path = sys.argv[2]

users_data: dict[str, list[str, int, bool]] = {}
top_users_string: str = "Top users:\n"
users_data_lock = threading.Lock()
top_users_string_lock = threading.Lock()

file = open(path, "r")
for line in file.readlines():
	line = line.strip()
	if line == "":
		continue
	user_data = line.split(" ")
	assert len(user_data) == 3
	try:
		users_data[user_data[0]] = [user_data[1], int(user_data[2]), False]
	except ValueError:
		print("Invalid database", file = sys.stderr)
		sys.exit(1)
file.close()

def updateData() -> None:
	
	while True:
		
		data: dict[str: list[str, int, bool]] = {}
		users_rating: list[tuple[int, str]] = []
		top_users: list[str] = []
		
		with users_data_lock:
			data = users_data
		file = open(path, "w")
		for item in data.items():
			users_rating.append((item[1][1], item[0]))
			file.write(item[0] + " " + item[1][0] + " " + str(item[1][1]) + "\n")
		file.close()
		
		users_rating.sort(reverse = True)
		for i in range(min(len(users_rating), 10)):
			top_users.append(users_rating[i][1])
		if len(users_rating) > 10:
			rating = users_rating[10][0]
			while len(top_users) and users_rating[len(top_users) - 1][0] == rating:
				top_users.pop(-1)
		
		rank = 1
		result = "Top users:\n"
		for i in range(len(top_users)):
			if i and users_rating[i][0] != users_rating[i - 1][0]:
				rank = i + 1
			result += top_users[i] + " is rank " + str(rank) + ". with the rating of " + str(users_rating[i][0]) + "\n"
		with top_users_string_lock:
			global top_users_string
			top_users_string = result
		print(result)
		
		time.sleep(10)
		
	return

update_thread = threading.Thread(target = updateData, daemon = True)
update_thread.start()

server.bind((host, port))
server.listen(16)

while True:

	client, address = server.accept()
	mode = ask(client, "Mode?")
	
	print("New Client for " + mode + ", Host: " + address[0] + ", Port: " + str(address[1]))
	
	if mode == "Register":
	
		with users_data_lock:
			username = ask(client, "Username?")
			if " " in username:
				send(client, "Invalid username! Username cann't contain space!")
			elif username in users_data:
				send(client, "This username has been used before!")
			else:
				send(client, "Accepted!")
				password = ask(client, "Password?")
				users_data[username] = [hashlib.sha256(password.encode()).hexdigest(), 0, True]
	
	elif mode == "Login":
	
		with users_data_lock:
			username = ask(client, "Username?")
			if username in users_data:
				send(client, "Accepted!")
				password = ask(client, "Password?")
				if hashlib.sha256(password.encode()).hexdigest() != users_data[username][0]:
					send(client, "Incorrect password!")
				elif users_data[username][2]:
					send(client, "This user has been logged in other place.")
				else:
					users_data[username][2] = True
					send(client, "Accepted!")
			else:
				send(client, "We didn't find the user!")
	
	elif mode == "GetPrefix":
		
		result = ""
		with top_users_string_lock:
			result = top_users_string
		username = ask(client, "Username?")
		result += "Username: " + username + "\nRating: "
		with users_data_lock:
			result += str(users_data[username][1])
		send(client, result)
	
	elif mode == "FreeUser":
	
		username = ask(client, "Username?")
		with users_data_lock:
			users_data[username][2] = False
	
	elif mode == "UpdateRating":
	
		username = ask(client, "Username?")
		diff = int(ask(client, "Diff?"))
		with users_data_lock:
			users_data[username][1] += diff
	
	client.close()

exit(0)
