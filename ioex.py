import os
import time
from typing import Queue

def colorThemeInit() -> None:
	os.system('')
	os.system("cls")
	print("\033[30m\033[47m", end="")
	print()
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

def getReact(queue: Queue[tuple[float, str]]) -> None:
	while True:
		react = getUntilInDict(
			"Do you wanna react? F-Pardon? F-Noway? F-Shot?(P/N/S): ", "Invalid reaction! F-Pardon? F-Noway? F-Shot?(P/N/S): ",
			{"p": "F-Pardon", "P": "F-Pardon", "n": "F-Noway", "N": "F-Noway", "s": "Shot", "S": "Shot"}
		)
		queue.put((time.time(), react))
	return