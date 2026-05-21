from xml.etree import ElementTree

CONFIG_FILE = "Config.xml"

# Singleton instance
_instance = None


class Config:
	"""
	Client config
	"""

	server_ip: str
	server_port: int
	timeout: int
	max_connection_tries: int

	conn_delay_base: int
	conn_delay_avg_extra: int

	exchanges_base: int
	exchanges_avg_extra: int
	exchange_delay_min: float
	exchange_delay_max: float

	def __init__(self):
		"""
		Creates a new instance by reading the config file
		"""
		root = ElementTree.parse(CONFIG_FILE).getroot()
		client_element = root.find("Client")

		connection_element = client_element.find("Connection")
		self.server_ip = connection_element.find("ServerIp").text
		self.server_port = int(connection_element.find("ServerPort").text)
		self.timeout = int(connection_element.find("Timeout").text)
		self.max_connection_tries = int(connection_element.find("ConnectionTries").text)

		conn_delay_element = client_element.find("ConnectionDelay")
		self.conn_delay_base = int(conn_delay_element.find("Base").text)
		self.conn_delay_avg_extra = int(conn_delay_element.find("AvgExtra").text)

		exchanges_element = client_element.find("Exchanges")
		self.exchanges_base = int(exchanges_element.find("Base").text)
		self.exchanges_avg_extra = int(exchanges_element.find("AvgExtra").text)

		exchange_delay_element = client_element.find("ExchangeDelay")
		self.exchange_delay_min = float(exchange_delay_element.find("Min").text)
		self.exchange_delay_max = float(exchange_delay_element.find("Max").text)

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
