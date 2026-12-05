"""
The Card class responsible for holding game's Cardazim implementation code
"""

from __future__ import annotations

import os
import struct

from crypt_image import CryptImage


class Card:
    """
    The class responsible for maintaining game cards containing a riddle
    """
    def __init__(self, name: str, creator: str, image: CryptImage, riddle: str,
                 solution: str | None) -> None:
        self.name = name
        self.creator = creator
        self.image = image
        self.riddle = riddle
        self.solution = solution

    def __repr__(self) -> str:
        return f"Card name={self.name}, creator={self.creator}"

    def __str__(self) -> str:
        return (f"Card {self.name} by {self.creator}\n"
                f"riddle: {self.riddle}\n"
                f"solution: {self.solution if self.solution is not None else "unsolved"}")

    @classmethod
    def create_from_path(cls, name: str, creator: str, path: str | os.PathLike, riddle: str,
                         solution: str) -> Card:
        """
        Return a new Card object with given card name, creator, image, riddle and solution

        Args:
            name (str): The card name
            creator (str): The card creator
            path (str | PathLike): The path of the card image
            riddle (str): The card riddle
            solution (str): The card riddle's solution

        Returns:
            Card: The new card created
        """
        return Card(name, creator, CryptImage.create_from_path(path), riddle, solution)

    def serialize(self) -> bytes:
        """
        Return a byte sequence representing the card in the following format:
            - uint32 representing the card name's length
            - The card's name
            - uint32 representing the card creator's name length
            - The card's creator
            - uint32 representing the card images's height
            - uint32 representing the card images's width
            - The card's bitmap
            - 32 bytes representing the card's hash
            - uint32 representing the card riddle's length
            - The card's riddle

        Raises:
            ValueError: Unencrypted image cannot be serialized

        Returns:
            bytes: The sequence representing the card
        """
        if self.image.get_key_hash() is None:
            raise ValueError("Unencrypted image cannot be serialized")

        return struct.pack((f"<I{len(self.name)}s"  # Name
                            f"<I{len(self.creator)}s"  # Creator
                            # Image
                            f"<I<I{self.image.get_size()[0] * self.image.get_size()[1] * 3}s"
                            f"32s"  # Hash
                            f"<I{len(self.riddle)}s"),  # Riddle
                           len(self.name),
                           self.name,
                           len(self.creator),
                           self.creator,
                           self.image.get_size()[0],
                           self.image.get_size()[1],
                           self.image.to_bytes(),
                           self.image.get_key_hash(),
                           len(self.riddle),
                           self.riddle)

    @classmethod
    def deserialize(cls, data: bytes) -> Card:
        """
        Return a new Card object from the given data sequence in the following format:
            - uint32 representing the card name's length
            - The card's name
            - uint32 representing the card creator's name length
            - The card's creator
            - uint32 representing the card images's height
            - uint32 representing the card images's width
            - The card's bitmap
            - 32 bytes representing the card's hash
            - uint32 representing the card riddle's length
            - The card's riddle

        The card's solution will be set to None

        Args:
            data (bytes): The card data sequence

        Raises:
            NotImplementedError: _description_

        Returns:
            Card: The new Card object
        """

        index = 0

        # Unpack name
        name_length = struct.unpack("<I", data[index:index+4])[0]
        index += 4
        card_name = struct.unpack(f"{name_length}s", data[index:index+name_length])[0]
        index += name_length

        # Unpack creator
        creator_length = struct.unpack("<I", data[index:index+4])[0]
        index += 4
        card_creator = struct.unpack(f"{creator_length}s", data[index:index+creator_length])[0]
        index += creator_length

        # Unpack image
