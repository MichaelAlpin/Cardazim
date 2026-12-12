"""
The code responsible for sending messages to the server
"""

import argparse
import os
import sys

from card import Card
from connection import Connection


def send_card(server_ip: str, server_port: int, name: str, creator: str, riddle: str,
              solution: str, path: str | os.PathLike) -> None:
    """
    Send card over the server

    Args:
        server_ip (str): The server's IP
        server_port (int): The server's port
        name (str): The card name
        creator (str): The card's creator
        riddle (str): The card's riddle
        solution (str): The riddle's solution
        path (str | os.PathLike): The card's texture path
    """
    card_to_send = Card.create_from_path(name, creator, path, riddle, solution)
    card_to_send.encrypt_by_solution()

    with Connection.connect(server_ip, server_port) as connection:
        print(f"Sending card '{card_to_send.name}' by {card_to_send.creator}...")
        card_sequence = card_to_send.serialize()
        connection.send_message(card_sequence)


def get_args() -> argparse.Namespace:
    """
    Parse the program arguments: The server address and the card metadata
    """
    parser = argparse.ArgumentParser(description="Send data to server.")
    parser.add_argument("server_ip", type=str, help="the server's ip")
    parser.add_argument("server_port", type=int, help="the server's port")
    parser.add_argument("name", type=str, help="the card's name")
    parser.add_argument("creator", type=str, help="the card's creator")
    parser.add_argument("riddle", type=str, help="the card's riddle")
    parser.add_argument("solution", type=str, help="the riddle's solution")
    parser.add_argument("path", type=str, help="the card's texture path")
    return parser.parse_args()


def main() -> int:
    """
    Implementation of CLI and sending data to server.
    """
    args = get_args()
    try:
        send_card(args.server_ip, args.server_port, args.name, args.creator, args.riddle,
                  args.solution, args.path)
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
