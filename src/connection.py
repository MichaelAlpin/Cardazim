"""
The client & server communication mechanics
"""
import socket


class Connection:
    """
    The class responsible for handling all of the server & client connections
    """
    def __init__(self, connection: socket.socket) -> None:
        self.sock = connection

    def __repr__(self) -> str:
        raise NotImplementedError()

    def __enter__(self) -> None:
        raise NotImplementedError()

    def __exit__(self, exc_type, exc_value, exc_traceback) -> None:
        raise NotImplementedError()

    def send_message(self, message: bytes) -> None:
        raise NotImplementedError()

    def receive_message(self) -> str:
        raise NotImplementedError()

    @classmethod
    def connect(cls, host, port) -> Connection:
        """
        Return a Connection object with the given host & port connection
        """
        raise NotImplementedError()

    def close(self) -> None:
        raise NotImplementedError()
