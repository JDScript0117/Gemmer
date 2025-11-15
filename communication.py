import socket

def ask(object: socket.socket, message: str) -> str:
	object.send(message.encode("utf-8"))
	return object.recv(1024).decode("utf-8")

def send(object: socket.socket, message: str) -> None:
	assert ask(object, message) == "ok"
	return
	
def recv(object: socket.socket, reply: str = "ok") -> str:
	result = object.recv(1024).decode("utf-8")
	object.send(reply.encode("utf-8"))
	return result
	
def answer(object: socket.socket, question: str, reply: str) -> None:
	assert object.recv(1024).decode("utf-8") == question
	object.send(reply.encode("utf-8"))
	return
