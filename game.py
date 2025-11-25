import sys
import subprocess
from ioex import *
from communication import *

colorThemeInit()

assert len(sys.argv) == 4

host = sys.argv[1]
gameroom_port = int(sys.argv[2])
username = sys.argv[3]
gameroom = socket.socket()
gameroom.connect((host, gameroom_port))
answer(gameroom, "Username?", username)

chat_process = subprocess.Popen(["python", "-u", "chat.py", host, recv(gameroom), username], creationflags = subprocess.CREATE_NEW_CONSOLE)

question_answer = ""
reaction: tuple[float, str] = (0, "None")

while True:

	mode = recv(gameroom)
	
	if mode == "Mode-Print":
		print(recv(gameroom))
	
	if mode == "Mode-Command":
		os.system(recv(gameroom))
	
	if mode == "Mode-Ask":
		question = recv(gameroom)
		fail = recv(gameroom)
		trans = recvDict(gameroom)
		question_answer = getUntilInDict(question, fail, trans)
	
	if mode == "Mode-GetAnswer":
		answer(gameroom, "Answer?", question_answer)
	
	if mode == "Mode-React":
		question = recv(gameroom)
		fail = recv(gameroom)
		trans = recvDict(gameroom)
		react_time = float(recv(gameroom))
		reaction = react(question, fail, trans, react_time)
	
	if mode == "Mode-GetReaction":
		answer(gameroom, "Time?", str(reaction[0]))
		answer(gameroom, "Reaction?", reaction[1])
		reaction = (0, "None")
	
	if mode == "Mode-EndGame":
		break

gameroom.close()
time.sleep(10)
exit(0)