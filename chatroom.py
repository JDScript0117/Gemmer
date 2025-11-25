import sys
from communication import *
from randomex import *
from constants import *

assert len(sys.argv) == 2

chatroom = socket.socket()
host = socket.gethostname()
port = int(sys.argv[1])
chatroom.bind((host, port))
chatroom.listen(16)

players: list[socket.socket] = []
banned_players: set[str] = set()

while True:
    
    client, address = chatroom.accept()
    mode = ask(client, "Mode?")

    if mode == "EndGame":
        client.close()
        break

    elif mode == "BanPlayer":
        username = ask(client, "Username?")
        banned_players.add(username)
        message = randomChoice(LEAVING_MESSAGE)
        for player in players:
            send(player, "[" + username + "]: " + message)

    elif mode == "RecvMessage":
        players.append(client)
        continue
    
    elif mode == "SendMessage":
        username = ask(client, "Username?")
        message = ask(client, "Message?")
        if username not in banned_players:
            for player in players:
                send(player, "[" + username + "]: " + message)
    
    client.close()

for player in players:
    send(player, "The game is end.")
    player.close()

exit(0)
