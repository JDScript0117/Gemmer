import os
import time
import msvcrt
import sys

def colorThemeInit() -> None:
	os.system("cls")
	os.system('')
	sys.stdout.write("\033[30m\033[47m\n")
	os.system("cls")
	return

def clear_terminal() -> None:
	if os.name == "nt":
		os.system("cls")
	else:
		os.system("clear")
	return

def getUntilInDict(question: str, fail: str, trans: dict[str, str]) -> str:
	result = input(question)
	while result not in trans:
		result = input(fail)
	return trans[result]

def react(question: str, fail: str, trans: dict[str, str], react_time: float) -> tuple[float, str]:
	start_time = time.time()
	preffix = question
	buf = ""
	sys.stdout.write(preffix + buf)
	while time.time() - start_time < react_time:
		if msvcrt.kbhit():
			sys.stdout.write('\r\033[K')
			ch = msvcrt.getwch()
			if ch == '\r':
				sys.stdout.write(preffix + buf + '\n')
				if buf in trans:
					return (time.time(), trans[buf])
				preffix = fail
				buf = ""
			elif ch == '\x08':
				buf = buf[:-1]
			else:
				buf += ch
			sys.stdout.write(preffix + buf)
		time.sleep(0.02)
	sys.stdout.write('\r\033[K')
	return (0, "None")
