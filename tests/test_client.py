"""
Cardazim tests
"""
import os
import sys

import pytest
from PIL import Image

sys.path.append('src/')

from client import send_card
from connection import Connection
from card import Card
from card_manager import CardManager


# The cards used for the tests
card_bucket = [
    (5555, "Michael", "Alpin", "How are you?", "nice!", "cat.png"),
    (6543, "Gordon", "Ramsay", "What time is it?", "4", "dog.jpg"),
    (1234, "Michelle", "Obama", "What's 5 + 5?", "10", "owl.png"),
    (9999, "", "", "", "", "A.png"),
    (9999, "A", "", "", "", "A.png"),
    (9999, "", "A", "", "", "A.png"),
    (4500, "0", "0", "A", "", "B B.jpg"),
    (4567, "?", "\n", " ", "    ", "C.jpg"),
    (7777, "@", "\'\'", " \'", "\"", "2.png"),
    (7777, "-", "-", "-", "-", "2.png"),
]


@pytest.mark.parametrize("port,name,creator,riddle,solution,filename", card_bucket)
def test_regular_card_transfer(_mock_socket, tmp_path: str | os.PathLike, port, name, creator,
                               riddle, solution, filename):
    """
    Test the standard image transportation and verify the image's attributes
    """
    # Create & save image file
    tmp_file = str(tmp_path) + '/' + filename
    img = Image.new('RGB', (500, 500), (50, 50, 50))
    img.save(tmp_file)

    # Encrypt & send the card to the socket
    with open(tmp_file, "r"):
        send_card("127.0.0.1", port, name, creator, riddle, solution, tmp_file)

    with Connection.connect("127.0.0.1", port) as conn:
        # Retrieve the card
        received_card = Card.deserialize(conn.receive_payload())
        conn.close()

        # Compare the received card's attributes to the attributes of the card we sent
        assert received_card.name == name
        assert received_card.creator == creator
        assert received_card.riddle == riddle
        assert received_card.solution is None  # The solution on the received card should be None
        assert received_card.image.decrypt(solution + "a") is False
        assert received_card.image.decrypt(solution + "0") is False
        assert received_card.image.decrypt(solution) is True


@pytest.mark.parametrize("port,name,creator,riddle,solution,filename", card_bucket)
def test_nonencrypted_card_serialization(_mock_socket, tmp_path: str | os.PathLike, port, name,
                                         creator, riddle, solution, filename):
    """
    Verify that the image cannot be serialized unencrypted
    """
    # Create & save image file
    tmp_file = str(tmp_path) + '/' + filename
    img = Image.new('RGB', (500, 500), (50, 50, 50))
    img.save(tmp_file)

    with open(tmp_file, "r"):
        card_to_send = Card.create_from_path(name, creator, tmp_file, riddle, solution)

        # Verify that the card cannot be serialized before encryption
        with pytest.raises(RuntimeError, match='Unencrypted image cannot be serialized'):
            card_to_send.serialize()

        # Verify that the card can be serialized after encryption
        card_to_send.encrypt_by_solution()
        card_to_send.serialize()


@pytest.mark.parametrize("port,name,creator,riddle,solution,filename", card_bucket)
def test_encryption_by_solution(_mock_socket, tmp_path: str | os.PathLike, port, name,
                                creator, riddle, solution, filename):
    """
    Test the Card's encrypt_by_solution & decrypt_by_solution methods
    """
    # Create & save image file
    tmp_file = str(tmp_path) + '/' + filename
    img = Image.new('RGB', (500, 500), (50, 50, 50))
    img.save(tmp_file)

    with open(tmp_file, "r"):
        # Verify that first encrypt_by_solution works
        card_to_send = Card.create_from_path(name, creator, tmp_file, riddle, solution)
        card_to_send.encrypt_by_solution()

        # Verify that encrypted image cannot be encrypted again
        with pytest.raises(RuntimeError, match='Image is already encrypted'):
            card_to_send.encrypt_by_solution()

        with Connection.connect("127.0.0.1", port) as conn:
            conn.send_message(card_to_send.serialize())

    with Connection.connect("127.0.0.1", port) as conn:
        received_card = Card.deserialize(conn.receive_payload())
        conn.close()

        # Verify that card with an empty solution cannot be decrypted by solution
        with pytest.raises(RuntimeError, match='Card\'s solution is not present'):
            received_card.decrypt_by_solution()

        # Verify that first decrypt_by_solution works
        received_card.solution = solution
        received_card.decrypt_by_solution()

        # Verify that decrypted image cannot be decrypted again
        with pytest.raises(RuntimeError, match='The image is not encrypted'):
            received_card.decrypt_by_solution()


@pytest.mark.parametrize("port,name,creator,riddle,solution,filename", card_bucket)
def test_card_manager(_mock_socket, tmp_path: str | os.PathLike, port, name,
                      creator, riddle, solution, filename):
    """
    Test the CardManager class behavior
    """
    # Create & save image file
    tmp_file = str(tmp_path) + '/' + filename
    img = Image.new('RGB', (500, 500), (50, 50, 50))
    img.save(tmp_file)

    # Create the card manager
    tmp_data_dir = str(tmp_path) + "/" + "data"
    manager = CardManager(tmp_data_dir)

    with open(tmp_file, "r"):
        card_to_store = Card.create_from_path(name, creator, tmp_file, riddle, solution)
        card_id = CardManager.get_identifier(card_to_store)

        if ((not name.isalnum() and len(name) > 0) or (not creator.isalnum() and len(creator) > 0)):
            # Test fail in illegal card names / creators savings
            with pytest.raises(ValueError, match='The card\'s name & creator cannot contain non '
                                                 'alphanumeric characters'):
                manager.save(card_to_store)

            # Test ValueError throw in identifiers potentially making up bad filenames
            with pytest.raises(ValueError, match='The requested identifier is not a legal card '
                                                 'identifier'):
                manager.load(CardManager.get_identifier(card_to_store))

            return

        # Test solved card saving & loading
        manager.save(card_to_store)
        loaded_card = manager.load(card_id)

        assert loaded_card.name == name
        assert loaded_card.creator == creator
        assert loaded_card.riddle == riddle
        assert loaded_card.solution == solution

        assert os.path.exists(f"{tmp_data_dir}/solved_cards/{card_id}")
        assert not os.path.exists(f"{tmp_data_dir}/unsolved_cards/{card_id}")

        card_to_store.encrypt_by_solution()

        # Test unsolved card saving & loading
        card_to_store.solution = None
        manager.save(card_to_store)
        loaded_card = manager.load(CardManager.get_identifier(card_to_store))

        assert loaded_card.name == name
        assert loaded_card.creator == creator
        assert loaded_card.riddle == riddle
        assert loaded_card.solution is None

        # Test multiple saves
        manager.save(card_to_store)
        manager.save(card_to_store)
        manager.save(card_to_store)

        assert os.path.exists(f"{tmp_data_dir}/unsolved_cards/{card_id}")
        assert not os.path.exists(f"{tmp_data_dir}/solved_cards/{card_id}")

        # Test deletion from unsolved cards when saving solved card
        card_to_store.solution = solution
        manager.save(card_to_store)

        assert os.path.exists(f"{tmp_data_dir}/solved_cards/{card_id}")
        assert not os.path.exists(f"{tmp_data_dir}/unsolved_cards/{card_id}")

        # Test error on loading non-stored card
        manager.save(card_to_store)
        second_card = Card.create_from_path(name + "A", creator, tmp_file, riddle, solution)
        with pytest.raises(RuntimeError, match='The requested card is not stored in the card '
                                               'manager'):
            manager.load(CardManager.get_identifier(second_card))

        manager.save(second_card)
        manager.load(CardManager.get_identifier(second_card))
