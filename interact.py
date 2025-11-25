import time
from constants import *
from communication import *

def sendMessage(gameroom: socket.socket, username: str, message: str) -> None:
	while message[-1] == "\n":
		message = message[:-1]
	answer(gameroom, "Mode?", "Mode-Print")
	answer(gameroom, "Username?", username)
	answer(gameroom, "Message?", message)
	return

def sendCommand(gameroom: socket.socket, username: str, command: str) -> None:
	answer(gameroom, "Mode?", "Mode-Command")
	answer(gameroom, "Username?", username)
	answer(gameroom, "Command?", command)
	return

def askQuestion(gameroom: socket.socket, username: str, question: str, fail: str, trans: dict[str, str]) -> None:
	assert trans
	while question[-1] == "\n":
		question = question[:-1]
	while fail[-1] == "\n":
		fail = fail[:-1]
	question += "\n"
	fail += "\n"
	answer(gameroom, "Mode?", "Mode-Ask")
	answer(gameroom, "Username?", username)
	answer(gameroom, "Question?", question)
	answer(gameroom, "Fail?", fail)
	answerDict(gameroom, trans)
	return

def getAnswer(gameroom: socket.socket, username: str) -> str:
	answer(gameroom, "Mode?", "Mode-GetAnswer")
	answer(gameroom, "Username?", username)
	return recv(gameroom)

def askReact(gameroom: socket.socket, username: str, question: str, fail: str, trans: dict[str, str], react_time: float = REACTING_TIME) -> None:
	assert trans
	while question[-1] == "\n":
		question = question[:-1]
	while fail[-1] == "\n":
		fail = fail[:-1]
	answer(gameroom, "Mode?", "Mode-React")
	answer(gameroom, "Username?", username)
	answer(gameroom, "Question?", question)
	answer(gameroom, "Fail?", fail)
	answerDict(gameroom, trans)
	answer(gameroom, "Time?", str(react_time))
	return

def getReaction(gameroom: socket.socket, username: str) -> tuple[float, str]:
	answer(gameroom, "Mode?", "Mode-GetReaction")
	answer(gameroom, "Username?", username)
	react_time = float(recv(gameroom))
	reaction = recv(gameroom)
	return (react_time, reaction)

def die(gameroom: socket.socket, username: str) -> None:
	answer(gameroom, "Mode?", "Mode-Die")
	answer(gameroom, "Username?", username)
	return

def endGame(gameroom: socket.socket, rating_diff: dict[str, int]) -> None:
	answer(gameroom, "Mode?", "Mode-EndGame")
	answerDict(gameroom, rating_diff)
	return
