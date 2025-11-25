import socket
import time

def send(object: socket.socket, message: str) -> None:
	assert ask(object, message) == "ok"
	return
	
def recv(object: socket.socket, reply: str = "ok") -> str:
	result = object.recv(4096).decode("utf-8")
	object.send(reply.encode("utf-8"))
	return result

def sendDict(object: socket.socket, table: dict) -> None:
	for key, value in table.items():
		send(object, "Key-" + str(key))
		send(object, "Value-" + str(value))
	send(object, "Special-End")
	return

def recvDict(object: socket.socket) -> dict[str, str]:
	result = recv(object)
	table: dict[str, str] = {}
	while result[:4] == "Key-":
		key = result[4:]
		result = recv(object)
		assert result[:6] == "Value-"
		value = result[6:]
		result = recv(object)
		table[key] = value
	assert result == "Special-End"
	return table
	
def recv(object: socket.socket, reply: str = "ok") -> str:
	result = object.recv(4096).decode("utf-8")
	object.send(reply.encode("utf-8"))
	return result

def ask(object: socket.socket, message: str) -> str:
	object.send(message.encode("utf-8"))
	return object.recv(4096).decode("utf-8")
	
def answer(object: socket.socket, question: str, reply: str) -> None:
	msg = object.recv(4096).decode("utf-8")
	if msg != question:
		print(msg)
	assert msg == question
	object.send(reply.encode("utf-8"))
	return

def askDict(object: socket.socket) -> dict[str, str]:
	table: dict[str, str] = {}
	while ask(object, "Continue?") == "Yes":
		key = ask(object, "Key?")
		value = ask(object, "Value?")
		table[key] = value
	return table

def answerDict(object: socket.socket, table: dict) -> None:
	for key, value in table.items():
		answer(object, "Continue?", "Yes")
		answer(object, "Key?", str(key))
		answer(object, "Value?", str(value))
	answer(object, "Continue?", "No")
	return
