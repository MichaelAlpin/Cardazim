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
        return ""

    def __enter__(self) -> None:
        pass

    def __exit__(self, exc_type, exc_value, exc_traceback) -> None:
        pass

    def send_message(self, message: bytes) -> None:
        pass

    def receive_message(self) -> str:
        return ""

    @classmethod
    def connect(cls, host, port) -> Connection:
        """
        Return a Connection object with the given host & port connection
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((host, port))
        return Connection(sock)

    def close(self) -> None:
        pass
