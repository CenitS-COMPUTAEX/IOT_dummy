import ctypes
import os
import signal
import sys

from client.client import Client
from defs import utils
from server.server import Server


def main():
	args = sys.argv
	if os.name == "nt":
		# Required to catch KeyboardInterrupt if the program is run as a subprocess on Windows
		ctypes.windll.kernel32.SetConsoleCtrlHandler(None, 0)
	elif os.name == "posix":
		# Required to receive SIGINT when running as a background process on Unix
		signal.signal(signal.SIGINT, signal.default_int_handler)

	# Parse flags first
	duration = -1
	if "--duration" in args:
		duration = float(utils.pop_flag_param(args, "--duration"))
		if duration <= 0:
			print("If specified, duration must be > 0")
			return 1

	if len(args) == 2:
		mode = args[1]
		if mode == "client":
			Client().run(duration)
		elif mode == "server":
			Server().run(duration)
	else:
		print_help()


def print_help():
	print("Usage: " + utils.get_script_name(sys.argv[0]) + " mode\n"
		"mode: Whether to run the script as a client or as a server. Possible values:\n"
		"  client: Client mode - Send random data to the server defined on the config file.\n"
		"  server: Server mode - Receive data from clients and reply to them.\n"
		"Flags:\n"
		"--duration <time>: Exit after <time> minutes.")


if __name__ == '__main__':
	main()
