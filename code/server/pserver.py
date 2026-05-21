from paramiko.common import OPEN_SUCCEEDED, OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED, AUTH_SUCCESSFUL
from paramiko.server import ServerInterface

from server.config import Config


class PServer(ServerInterface):
	"""
	Class used to implement the server interface provided by the Paramiko library
	"""

	config: Config

	def __init__(self, config: Config):
		self.config = config

	def check_channel_request(self, kind, chanid) -> int:
		if kind == "session":
			return OPEN_SUCCEEDED
		else:
			return OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED

	def get_allowed_auths(self, username: str) -> str:
		return "none"

	def check_auth_none(self, username: str) -> int:
		return AUTH_SUCCESSFUL
