import sys
from communication import *

assert len(sys.argv) == 4

host = sys.argv[1]
gameroom_port = int(sys.argv[2])
username = sys.argv[3]
gameroom = socket.socket()
gameroom.connect((host, gameroom_port))
answer(gameroom, "Username?", username)

while True:

	mode = recv(gameroom)
	
	if mode == "Mode-EndGame":
		break

exit(0)
