"""
The mechanics responsible for server running and connection listening
"""

import socket

from connection import Connection


class Listener:
    """
    The class responsible for connection listening
    """
    def __init__(self, host, port, backlog=1000) -> None:
        self.host = host
        self.port = port
        self.backlog = backlog

        # Initialize socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.bind((host, port))

    def __repr__(self) -> str:
        return f'Listener(port={self.port}, host="{self.host}", backlog={self.backlog})'

    def __enter__(self) -> None:
        self.start()

    def __exit__(self, exc_type, exc_value, exc_traceback) -> None:
        self.stop()

    def start(self) -> None:
        """
        Start listening to incoming connections
        """
        self.sock.listen()

    def stop(self) -> None:
        """
        Stop listening to incoming connections
        """
        self.sock.close()

    def accept(self) -> Connection:
        """
        Wait for a connection and return it
        """
        conn, _ = self.sock.accept()
        return Connection(conn)
