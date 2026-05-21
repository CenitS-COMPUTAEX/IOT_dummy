import os
import random
import socket
import time

import numpy as np
import paramiko
from paramiko.client import SSHClient
from paramiko.ssh_exception import SSHException, NoValidConnectionsError

import defs.constants as Cst
# noinspection PyUnresolvedReferences
# The IDE incorrectly assumes that "server" refers to the current file
from client.config import Config as Cfg
from defs.utils import log


class Client:
	# Timeout when sending or receiving data, in seconds
	TIMEOUT = 10

	config: Cfg
	ssh: SSHClient

	def __init__(self):
		self.config = Cfg.get()
		self.ssh = paramiko.SSHClient()
		self.ssh.load_system_host_keys()
		self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

		# Stop Paramiko from printing exceptions to the console. We'll catch them and deal with them if required.
		# noinspection PyUnresolvedReferences
		paramiko.util.log_to_file(os.devnull)

	def run(self, duration: float = -1):
		if duration == -1:
			end_time = -1
		else:
			end_time = time.time() + duration * 60

		try:
			while end_time == -1 or time.time() < end_time:
				sleep_time = self.config.conn_delay_base + random.expovariate(1 / self.config.conn_delay_avg_extra)
				log("Sleeping for " + str(sleep_time) + " seconds.")
				time.sleep(sleep_time)
				if end_time == -1 or time.time() < end_time:
					self._single_connection()
		except KeyboardInterrupt:
			pass

	def _single_connection(self):
		"""
		Tries to connect to the mock server. If the connection succeeds, exchanges dummy data for a while and then
		closes the connection.
		"""
		tries = Cfg.get().max_connection_tries
		while True:
			try:
				self._connect()
				break
			except socket.timeout:
				log("Warning: Connection to the mock server timed out")
				return
			except (SSHException, paramiko.SSHException, NoValidConnectionsError, OSError, EOFError):
				tries -= 1
				if tries > 0:
					log("Warning: Failed to estabilish SSH connection to the mock server. Retrying.")
					time.sleep(0.1)
				else:
					log("Warning: Reached max tries while attempting to connect to the mock server. Aborting.")
					return

		# Random amount of data exchanges
		channel = self.ssh.get_transport().open_session()
		channel.settimeout(self.TIMEOUT)
		log("Open channel")
		for i in range(self.config.exchanges_base + np.random.geometric(1 / self.config.exchanges_avg_extra)):
			data = os.urandom(random.randrange(Cst.MAX_DATA_SIZE) + 1)
			log("Send data. Length: " + str(len(data)) + " bytes.")
			try:
				channel.sendall(data)

				# Wait for the response
				channel.recv(Cst.MAX_DATA_SIZE)
			except (SSHException, paramiko.SSHException, NoValidConnectionsError, ConnectionResetError, socket.timeout,
				socket.error):
				log("Connection error when sending or receiving data.")

			# Wait a random amount of time before the next exchange
			time.sleep(random.uniform(self.config.exchange_delay_min, self.config.exchange_delay_max))
		log("Close channel")
		try:
			channel.close()
		except (SSHException, paramiko.SSHException, NoValidConnectionsError, ConnectionResetError, socket.timeout,
			socket.error):
			log("Connection error when closing channel")

	def _connect(self):
		# Workaround to connect without authentication
		# https://github.com/paramiko/paramiko/issues/890#issuecomment-906893725
		try:
			self.ssh.connect(self.config.server_ip, self.config.server_port,
				timeout=self.config.timeout)
		except SSHException:
			self.ssh.get_transport().auth_none("")
