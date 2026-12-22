"""
The code responsible for running the server and getting cards from clients
"""

import argparse
import os
import sys
import threading

from card import Card
from card_manager import CardManager
from connection import Connection
from listener import Listener


def handle_connection(conn: Connection, card_files_path: str | os.PathLike) -> None:
    """
    Receive the card sent from the active connection and save it in the given path

    Args:
        conn (Connection): The received connection
        card_files_path (str | os.PathLike): The path to save the card in
    """
    received_card = Card.deserialize(conn.receive_payload())
    print("Received card.")

    manager = CardManager(card_files_path)
    saved_path = manager.save(received_card)
    print(f"Saved card to path '{saved_path}'")

    conn.close()


def run_server(ip: str, port: int, card_files_path: str | os.PathLike) -> None:
    """
    Listen to and handle incoming connections on the given address

    Args:
        ip (str): The server's IP
        port (int): The server's port
        card_files_path (str | os.PathLike): The path to save the card files in
    """
    with Listener(port, ip) as listener:
        listener.start()

        while True:
            conn = listener.accept()
            t = threading.Thread(target=handle_connection, args=(conn, card_files_path, ))
            t.start()


def get_args() -> argparse.Namespace:
    """
    Parse the program arguments: The server address and the path for the card files
    """
    parser = argparse.ArgumentParser(description="Listen to incoming server connections.")
    parser.add_argument("server_ip", type=str, help="the server's ip")
    parser.add_argument("server_port", type=int, help="the server's port")
    parser.add_argument("card_files_path", type=str, help="the path to save the card files in")
    return parser.parse_args()


def main() -> int:
    """
    Implementation of CLI and starting a server.
    """
    args = get_args()
    try:
        run_server(args.server_ip, args.server_port, args.card_files_path)
    except OSError as error:
        print(f"ERROR: {error}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
