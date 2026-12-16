"""
The MockSocket class implementation
"""

import socket

import pytest


class MockSocket:
    """
    The class mocking the socket module on 127.0.0.1 connections on a single port, used for pytests
    """
    sent_data = b''

    def __init__(self, family: socket.AddressFamily | int = -1,
                 socket_type: socket.SocketKind | int = -1) -> None:
        self.addr = None

    def connect(self, addr: tuple[str, int]) -> None:
        """
        Set the address of the socket
        """
        self.addr = addr

    def sendall(self, data: bytes) -> None:
        """
        Send data to the socket
        """
        MockSocket.sent_data += data

    def recv(self, num: int) -> bytes:
        """
        Return and clear the given number of bytes from the socket's data buffer
        If the given amount is bigger then the size of the data, return the data only

        Args:
            num (int): The amount of bytes to receive

        Returns:
            bytes: The socket's data
        """
        if num > len(MockSocket.sent_data):
            result = MockSocket.sent_data
            MockSocket.sent_data = b''
            return result

        result = MockSocket.sent_data[:num]
        MockSocket.sent_data = MockSocket.sent_data[num:]
        return result

    def close(self) -> None:
        """
        Close the socket
        """


@pytest.fixture
def _mock_socket(monkeypatch):
    monkeypatch.setattr(socket, 'socket', MockSocket)
