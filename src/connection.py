"""
The client & server communication mechanics
"""

from __future__ import annotations

import socket
import struct
from types import TracebackType
from typing import Self


class Connection:
    """
    The class responsible for handling all of the server & client connections
    """
    def __init__(self, connection: socket.socket) -> None:
        self.conn = connection

    def __repr__(self) -> str:
        sock_addr = self.conn.getsockname()
        peer_addr = self.conn.getpeername()
        return f"<Connection from {sock_addr[0]}:{sock_addr[1]} to {peer_addr[0]}:{peer_addr[1]}>"

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc_value: BaseException | None,
                 exc_traceback: TracebackType | None) -> None:
        self.close()

    def send_message(self, message: bytes) -> None:
        """
        Send the given message to the connection socket in the following format:
            - uint32 representing the message's length
            - The message

        Raises:
            ValueError: The given message is too long
        """
        if len(message) > 0xffffffff:
            # Bad argument: the given message is too big to send
            raise ValueError("The given message is too long")

        self.conn.sendall(struct.pack(f"<I{len(message)}s", len(message), message))

    def receive_payload(self) -> bytes:
        """
        Return the byte payload received from the connection socket in the following format:
            - uint32 representing the message's length
            - The message

        Raises:
            ConnectionResetError: The connection was closed before fully receiving the message

        Returns:
            bytes: The received payload
        """
        # Retrieve the message length
        len_field = b''
        while len(len_field) < 4:
            received_payload = self.conn.recv(4 - len(len_field))

            if len(received_payload) == 0:
                # ERROR: The connection was closed before fully receiving the message
                raise ConnectionResetError("Connection closed before fully reading the message")

            len_field += received_payload

        message_length = struct.unpack("<I", len_field)[0]

        # Retrieve the message data
        data_field = b''
        while len(data_field) < message_length:
            received_payload = self.conn.recv(message_length - len(data_field))

            if len(received_payload) == 0:
                # ERROR: The connection was closed before fully receiving the message
                raise ConnectionResetError("Connection closed before fully reading the message")

            data_field += received_payload

        return data_field

    def receive_message(self) -> str:
        """
        Return the message string received from the connection socket in the following format:
            - uint32 representing the message's length
            - The message

        Raises:
            ConnectionResetError: The connection was closed before fully receiving the message

        Returns:
            str: The received message
        """
        return self.receive_payload().decode("utf-8")

    @classmethod
    def connect(cls, host: str, port: int) -> Connection:
        """
        Return a Connection object connected to the given host & port
        """
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((host, port))

        return Connection(sock)

    def close(self) -> None:
        """
        Close the connection
        """
        self.conn.close()
