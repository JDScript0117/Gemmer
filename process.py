import subprocess
import threading
import sys
import time
import os
import _io
import signal

def streamForwarder(pipe: _io.FileIO, target: _io.TextIOWrapper, prefix: str = "") -> None:
	for line in iter(pipe.readline, ''):
		target.write(prefix + line)
		target.flush()
	pipe.close()
	return

def runSubprocess(command: list[str], name: str) -> tuple[subprocess.Popen, tuple[threading.Thread, ...]]:
	process = subprocess.Popen(command, stdout = subprocess.PIPE, stderr = subprocess.PIPE, text = True)
	thread_out = threading.Thread(target = streamForwarder, args = (process.stdout, sys.stdout, "[" + name + ".stdout]"), daemon = True)
	thread_err = threading.Thread(target = streamForwarder, args = (process.stderr, sys.stderr, "[" + name + ".stderr]"), daemon = True)
	thread_out.start()
	thread_err.start()
	return process, (thread_out, thread_err)

def monitorProcess(process: subprocess.Popen, threads: tuple[threading.Thread, ...], check_interval: float = 0.2) -> None:
	while True:
		return_code = process.poll()
		if return_code is None:
			time.sleep(check_interval)
			continue
		for thread in threads:
			thread.join(timeout = 0.5)
		if return_code != 0:
			os.kill(os.getpid(), signal.SIGTERM)
		break
	return

def runCode(name: str, args: tuple[str, ...]) -> None:
	command = ["python", "-u", name + ".py"]
	for arg in args:
		command.append(arg)
	process, threads = runSubprocess(command, name)
	thread_monitor = threading.Thread(target = monitorProcess, args = (process, threads), daemon = True)
	thread_monitor.start()
	return

def runCodeInNewWindowAndWaiting(name: str, args: tuple[str, ...]) -> None:
	command = ["python", "-u", name + ".py"]
	for arg in args:
		command.append(arg)
	process = subprocess.Popen(command, creationflags = subprocess.CREATE_NEW_CONSOLE)
	process.wait()
	return
