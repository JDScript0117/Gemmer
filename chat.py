import msvcrt
from ioex import *
from process import *
from communication import *

colorThemeInit()

assert len(sys.argv) == 4

chatroom_host = sys.argv[1]
chatroom_port = int(sys.argv[2])
username = sys.argv[3]

chatroom_recv = socket.socket()
chatroom_recv.connect((chatroom_host, chatroom_port))
answer(chatroom_recv, "Mode?", "RecvMessage")

input_buf = ""
input_buf_lock = threading.Lock()
io_lock = threading.Lock()

def sendMessage() -> None:

    global input_buf

    while True:
        ch = msvcrt.getwch()

        with io_lock:
            sys.stdout.write('\r\033[K')

            if ch == '\r':
                chatroom_send = socket.socket()
                chatroom_send.connect((chatroom_host, chatroom_port))
                answer(chatroom_send, "Mode?", "SendMessage")
                answer(chatroom_send, "Username?", username)
                answer(chatroom_send, "Message?", input_buf)
                chatroom_send.close()
                with input_buf_lock:
                    input_buf = ""

            elif ch == "\x08":
                with input_buf_lock:
                    input_buf = input_buf[:-1]
            
            else:
                input_buf += ch
            
            sys.stdout.write("Chat Channel > " + input_buf)
        
    return

sys.stdout.write("Chat Channel > ")
send_thread = threading.Thread(target = sendMessage, daemon = True)
send_thread.start()

while True:

    message = recv(chatroom_recv)

    with io_lock:
        sys.stdout.write('\r\033[K')
        print(message)
        sys.stdout.write("Chat Channel > " + input_buf)

    if message == "The game is end.":
        break

send_thread.join(timeout = 0.5)
chatroom_recv.close()
exit(0)