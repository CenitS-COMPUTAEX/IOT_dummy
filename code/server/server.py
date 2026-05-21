import random
import socket
import threading
import time

import paramiko
from paramiko.transport import Transport

from defs.utils import log
# noinspection PyUnresolvedReferences
# The IDE incorrectly assumes that "server" refers to the current file
from server.config import Config as Cfg
# noinspection PyUnresolvedReferences
from server.pserver import PServer
import defs.constants as Cst


class Server:
	"""
	Class that contains the main server implementation
	"""
	# Timeout when sending or receiving data, in seconds
	TIMEOUT = 10

	# Check for KeyboradInterrupt every these many seconds
	INTERRUPT_CHECK_INTERVAL = 5

	config: Cfg
	# Paramiko server used to receive connections from clients
	pserver: PServer

	def __init__(self):
		self.config = Cfg.get()
		self.pserver = PServer(self.config)

	def run(self, duration: float = -1):
		if duration == -1:
			end_time = -1
		else:
			end_time = time.time() + duration * 60

		log("Waiting for connections...")
		try:
			while end_time == -1 or time.time() < end_time:
				with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
					conn = None
					s.bind(("", Cfg.get().port))
					s.listen()
					s.settimeout(self.INTERRUPT_CHECK_INTERVAL)
					while not conn and (end_time == -1 or time.time() < end_time):
						try:
							conn, _ = s.accept()
						except TimeoutError:
							pass
						if conn:
							threading.Thread(target=self._handle_connection, args=[conn]).start()
		except KeyboardInterrupt:
			pass

	def _handle_connection(self, connection: socket.socket):
		"""
		Handles a newly started connection
		"""
		transport = Transport(connection)
		transport.load_server_moduli()
		transport.add_server_key(paramiko.RSAKey(filename=Cfg.get().server_key_file))
		transport.start_server(server=self.pserver)
		channel = transport.accept()

		channel_id = "0x" + format(random.randrange(0xFFFF), "X")

		if channel:
			channel.settimeout(self.TIMEOUT)
			log("Channel opened. ID: " + channel_id)
			while not channel.closed:
				try:
					data = channel.recv(Cst.MAX_DATA_SIZE)
					log("Received " + str(len(data)) + " bytes on channel " + channel_id)
					# Wait a random amount of time and then echo the data
					time.sleep(random.expovariate(1 / self.config.avg_response_delay))
					if not channel.closed:
						channel.send(data)
				except socket.timeout:
					# Wait a bit before sending the next chunk of data
					time.sleep(random.randrange(1, 4))
			log("Channel closed. ID: " + channel_id)
