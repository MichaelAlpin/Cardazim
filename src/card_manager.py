"""
The CardManager class implementation, responsible for saving and loading cards from the file system
"""
import json
import os
import pathlib
import shutil

from card import Card


class CardManager:
    """
    The class responsible for saving and loading cards from the file system
    """
    def __init__(self, dir_path: str | os.PathLike = '.') -> None:
        self.dir = dir_path
        self.solved_dir = f"{dir_path}/solved_cards"
        self.unsolved_dir = f"{dir_path}/unsolved_cards"

    def save(self, card: Card) -> str:
        """
        Save the given card to the file system by saving its information
        in the metadata.json & image.jpg files in the card's unique directory

        Args:
            card (Card): The card to save

        Raises:
            ValueError: The card's name & creator cannot contain non alphanumeric characters

        Returns:
            str: The path of the card's directory
        """
        # Make sure that the card contains legal name & creator name before saving
        if ((not card.name.isalnum() and len(card.name) > 0)
                or (not card.creator.isalnum() and len(card.creator) > 0)):
            raise ValueError("The card's name & creator cannot contain non alphanumeric characters")

        # Set the card directory name based on whether the card is solved
        card_id = CardManager.get_identifier(card)

        if card.solution is not None:
            card_directory_name = f"{self.solved_dir}/{card_id}"

            # Delete the card from the unsolved directory if exists
            if os.path.exists(f"{self.unsolved_dir}/{card_id}"):
                shutil.rmtree(f"{self.unsolved_dir}/{card_id}")
        else:
            card_directory_name = f"{self.unsolved_dir}/{card_id}"

            # Delete the card from the solved directory if exists
            if os.path.exists(f"{self.solved_dir}/{card_id}"):
                shutil.rmtree(f"{self.solved_dir}/{card_id}")

        # Create the card's directory
        card_directory_path = pathlib.Path(card_directory_name)
        card_directory_path.mkdir(parents=True, exist_ok=True)

        # Save card metadata
        card_info = {
            "name": card.name,
            "creator": card.creator,
            "riddle": card.riddle,
            "image_path": os.path.abspath(f"{card_directory_name}/image.jpg"),
        }
        if card.solution is not None:
            card_info["solution"] = card.solution

        with open(f"{card_directory_name}/metadata.json", "w") as f:
            f.write(json.dumps(card_info))

        # Save card image
        card.image.image.save(card_info["image_path"])

        return card_directory_name

    @classmethod
    def get_identifier(cls, card: Card) -> str:
        """
        Return a unique string identifier of the given card
        """
        return f"CARD-{card.name}-{card.creator}-{len(card.name)}"

    def load(self, identifier: str) -> Card:
        """
        Return the card stored in the file system with the given identifier

        Args:
            identifier (str): The card's CardManager identifier
            (can be retrieved from CardManager.get_identifier(card))

        Raises:
            RuntimeError:
                The requested card is not stored in the card manager,
                The identifier's metadata is incomplete,
            FileNotFoundError: The card's image file does not exist
            ValueError: The requested identifier is not a legal card identifier,

        Returns:
            Card: The loaded card
        """
        # Make sure we aren't trying to load illegal filenames from identifiers
        # A legal identifier will contain several alphanumeric characters and the "-" character only
        if identifier.count("-") != 3 or not identifier.replace("-", "").isalnum():
            raise ValueError("The requested identifier is not a legal card identifier")

        # Locate the location of the card directory
        if os.path.exists(f"{self.solved_dir}/{identifier}"):
            # The requested card is solved
            card_directory_name = f"{self.solved_dir}/{identifier}"
            card_is_solved = True
        elif os.path.exists(f"{self.unsolved_dir}/{identifier}"):
            # The requested card is unsolved
            card_directory_name = f"{self.unsolved_dir}/{identifier}"
            card_is_solved = False
        else:
            # The requested card is not stored
            raise RuntimeError("The requested card is not stored in the card manager")

        with open(f"{card_directory_name}/metadata.json") as f:
            card_info = json.load(f)

            if (not all(key in card_info for key in ["name", "creator", "riddle", "image_path"])
                    or card_is_solved and "solution" not in card_info):
                raise RuntimeError("The identifier's metadata is incomplete")

            if not os.path.exists(card_info["image_path"]):
                raise FileNotFoundError("The card's image file does not exist")

            return Card.create_from_path(card_info["name"], card_info["creator"],
                                         card_info["image_path"], card_info["riddle"],
                                         card_info["solution"] if card_is_solved else None)
