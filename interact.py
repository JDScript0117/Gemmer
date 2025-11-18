import time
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

def askQuestion(gameroom: socket.socket, username: str, question: str, fail: str, trans: dict[str, str]) -> str:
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
	return recv(gameroom)

def askReact(gameroom: socket.socket) -> list[tuple[str, str]]:
	answer(gameroom, "Mode?", "Mode-React")
	result: list[tuple[str, str]] = []
	for reaction in recv(gameroom).split('|'):
		result.append((reaction.split(':')[0], reaction.split(':')[1]))
	return result

def die(gameroom: socket.socket, username: str) -> None:
	answer(gameroom, "Mode?", "Mode-Die")
	answer(gameroom, "Username?", username)
	return

def endGame(gameroom: socket.socket, rating_diff: dict[str, int]) -> None:
	answer(gameroom, "Mode?", "Mode-EndGame")
	answerDict(gameroom, rating_diff)
	return
