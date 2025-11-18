import sys
import threading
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

while True:

	mode = recv(gameroom)
	
	if mode == "Mode-Print":
		print(recv(gameroom))
	
	if mode == "Mode-Command":
		os.system(recv(gameroom))
	
	if mode == "Mode-Ask":
		question = recv(gameroom)
		fail = recv(gameroom)
		table = recvDict(gameroom)
		answer(gameroom, "Result?", getUntilInDict(question, fail, table))
	
	if mode == "Mode-React":
		react_queue: Queue[tuple[float, str]] = Queue()
		react_thread = threading.Thread(target = getReact, args = (react_queue,), daemon = True)
		react_thread.start()
		react_thread.join(timeout = 1.5)
		sys.stdout.write('\n')
		react_result: str = ""
		while not react_queue.empty():
			react_time, reaction = react_queue.get()
			react_result += str(react_time) + ":" + reaction + "|"
		react_result = react_result[:-1]
		answer(gameroom, "Reaction?", react_result)
	
	if mode == "Mode-EndGame":
		break

gameroom.close()
time.sleep(10)
exit(0)