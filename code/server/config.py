from xml.etree import ElementTree

CONFIG_FILE = "Config.xml"

# Singleton instance
_instance = None


class Config:
	"""
	Server config
	"""

	# Port number to use when listening for connections
	port: int
	# Location of the file containing the server's own private key, which is used to sign packets.
	server_key_file: str
	# Average time to respond to client requests. Beta parameter of an exponential distribution.
	avg_response_delay: float

	def __init__(self):
		"""
		Creates a new instance by reading the config file
		"""
		root = ElementTree.parse(CONFIG_FILE).getroot()
		server_element = root.find("Server")

		self.port = int(server_element.find("Port").text)
		if self.port < 1024:
			print("Warning: Running on reserved port " + str(self.port) + ". Port number should be >= 1024.")
		self.server_key_file = server_element.find("ServerKeyFile").text

		self.avg_response_delay = float(server_element.find("AvgResponseDelay").text)

	@classmethod
	def get(cls):
		"""
		Returns an instance of this class. The instance will always be unique: once instantiated, no more copies
		will be created.
		"""

		global _instance
		if _instance is None:
			_instance = cls()
		return _instance
