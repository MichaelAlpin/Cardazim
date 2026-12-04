"""
The mechanics responsible for server running and connection listening
"""

import socket
from types import TracebackType
from typing import Self

from connection import Connection


class Listener:
    """
    The class responsible for connection listening
    """
    def __init__(self, port: int, host: str, backlog: int = 1000) -> None:
        self.port = port
        self.host = host
        self.backlog = backlog

        self.listening = False
        self.closed = False

        # Initialize socket
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((host, port))

    def __repr__(self) -> str:
        return f'Listener(port={self.port}, host="{self.host}", backlog={self.backlog})'

    def __enter__(self) -> Self:
        self.start()
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc_value: BaseException | None,
                 exc_traceback: TracebackType | None) -> None:
        self.stop()

    def start(self) -> None:
        """
        Start listening to incoming connections

        Raises:
            RuntimeError: The server socket has already been closed
        """
        if self.closed:
            # ERROR: The server socket has already been closed
            raise RuntimeError("The server is closed")

        self.sock.listen(self.backlog)
        self.listening = True

    def stop(self) -> None:
        """
        Stop listening to incoming connections
        """
        self.sock.close()
        self.listening = False
        self.closed = True

    def accept(self) -> Connection:
        """
        Wait for an incoming connection and return it

        Raises:
            RuntimeError: The server is currently not listening to incoming connections

        Returns:
            Connection: The connection accepted by the listener
        """
        if not self.listening:
            # ERROR: The server is currently not listening to incoming connections
            raise RuntimeError("The server is not listening to connections")

        conn, _ = self.sock.accept()
        return Connection(conn)
