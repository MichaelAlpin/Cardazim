"""
The code responsible for running the server and getting data from clients
"""

import argparse
import sys
import threading

from card import Card
from connection import Connection
from listener import Listener


def handle_connection(conn: Connection) -> None:
    """
    Receive the message from the active connection and print it
    """
    received_card = Card.deserialize(conn.receive_payload())

    print(f"Received card '{received_card.name}' by {received_card.creator}")

    conn.close()


def run_server(ip: str, port: int) -> None:
    """
    Listen to incoming connections on the given address
    """
    with Listener(port, ip) as listener:
        listener.start()

        while True:
            conn = listener.accept()
            t = threading.Thread(target=handle_connection, args=(conn, ))
            t.start()


def get_args() -> argparse.Namespace:
    """
    Parse the program arguments: server IP, server port
    """
    parser = argparse.ArgumentParser(description="Listen to incoming server connections.")
    parser.add_argument("server_ip", type=str, help="the server's ip")
    parser.add_argument("server_port", type=int, help="the server's port")
    return parser.parse_args()


def main() -> int:
    """
    Implementation of CLI and starting a server.
    """
    args = get_args()
    try:
        run_server(args.server_ip, args.server_port)
    except OSError as error:
        print(f"ERROR: {error}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
