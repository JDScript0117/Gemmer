import sys
import msvcrt
from process import *
from communication import *

assert len(sys.argv) == 4

chatroom_host = sys.argv[1]
chatroom_port = int(sys.argv[2])
username = sys.argv[3]

chatroom_recv = socket.socket()
chatroom_recv.connect((chatroom_host, chatroom_port))
answer(chatroom_recv, "Mode?", "RecvMessage")

input_buf = ""
input_buf_lock = threading.Thread()
io_lock = threading.Thread()

def sendMessage() -> None:

    while True:
        ch = msvcrt.getwch()

        with io_lock:
            sys.stdout.write('\x1b[2K')

            if ch == '\r':
                chatroom_send = socket.socket()
                chatroom_send.connect((chatroom_host, chatroom_port))
                answer(chatroom_send, "Mode?", "SendMessage")
                answer(chatroom_send, "Username?", username)
                answer(chatroom_send, "Message?", input_buf)
                chatroom_send.close()
                with input_buf_lock:
                    input_buf.clear()

            elif ch == "\x08":
                with input_buf_lock:
                    if input_buf:
                        input_buf.pop_back()
            
            else:
                input_buf += ch
            
            sys.stdout.write("> " + input_buf)
        
    return

send_thread = threading.Thread(target = sendMessage, daemon = True)
send_thread.start()

while True:
    message = recv(chatroom_recv)

    with io_lock:
        sys.stdout.write('\x1b[2K')
        print(recv(chatroom_recv))
        sys.stdout.write("> " + input_buf)

    if message == "The game is end.":
        break

send_thread.join(timeout = 0.5)
chatroom_recv.close()
exit(0)