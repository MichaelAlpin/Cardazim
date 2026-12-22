"""
The implementation of the Cardazim cards
"""

from __future__ import annotations

import os
import struct

import PIL.Image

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
        return f"<Card name={self.name}, creator={self.creator}>"

    def __str__(self) -> str:
        return (f"Card {self.name} by {self.creator}\n"
                f"riddle: {self.riddle}\n"
                f"solution: {self.solution if self.solution is not None else "unsolved"}")

    @classmethod
    def create_from_path(cls, name: str, creator: str, path: str | os.PathLike, riddle: str,
                         solution: str | None) -> Card:
        """
        Return a new Card object with given card name, creator, image, riddle and solution

        Args:
            name (str): The card name
            creator (str): The card creator
            path (str | PathLike): The path of the card image
            riddle (str): The card riddle
            solution (str | None): The card riddle's solution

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
            RuntimeError: Unencrypted image cannot be serialized
            RuntimeError: The card's image has invalid key hash length

        Returns:
            bytes: The sequence representing the card
        """
        image_key_hash = self.image.get_key_hash()
        if image_key_hash is None:
            raise RuntimeError("Unencrypted image cannot be serialized")
        elif len(image_key_hash) != 32:
            raise RuntimeError("The card's image has invalid key hash length")

        return struct.pack(("<"
                            f"I{len(self.name.encode("utf-8"))}s"  # Name
                            f"I{len(self.creator.encode("utf-8"))}s"  # Creator
                            # Image
                            f"II{self.image.get_size()[0] * self.image.get_size()[1] * 3}s"
                            "32s"  # Hash
                            f"I{len(self.riddle.encode("utf-8"))}s"),  # Riddle
                           len(self.name.encode("utf-8")),
                           self.name.encode("utf-8"),
                           len(self.creator.encode("utf-8")),
                           self.creator.encode("utf-8"),
                           self.image.get_size()[1],
                           self.image.get_size()[0],
                           self.image.to_bytes(),
                           image_key_hash,
                           len(self.riddle.encode("utf-8")),
                           self.riddle.encode("utf-8"))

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
            ValueError: The card data is incomplete/invalid

        Returns:
            Card: The new Card object
        """
        offset = 0

        try:
            # Unpack name
            name_length = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            card_name = struct.unpack_from(f"{name_length}s", data, offset)[0].decode("utf-8")
            offset += name_length

            # Unpack creator
            creator_length = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            card_creator = struct.unpack_from(f"{creator_length}s", data, offset)[0].decode("utf-8")
            offset += creator_length

            # Unpack image
            image_height = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            image_width = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            image_data = struct.unpack_from(f"{3 * image_height * image_width}s", data, offset)[0]
            offset += 3 * image_height * image_width

            # Unpack hash
            image_hash = struct.unpack_from("32s", data, offset)[0]
            offset += 32

            # Unpack riddle
            riddle_length = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            card_riddle = struct.unpack_from(f"{riddle_length}s", data, offset)[0].decode("utf-8")
        except struct.error as e:
            raise ValueError("The card data is incomplete/invalid") from e

        # Create image
        image_object = PIL.Image.frombytes("RGB", (image_width, image_height), image_data)
        card_image = CryptImage(image_object)
        card_image.set_key_hash(image_hash)

        return Card(card_name, card_creator, card_image, card_riddle, None)

    def encrypt_by_solution(self) -> None:
        """
        Encrypt the card's image with the card's solution

        Raises:
            RuntimeError: Card's solution is not present
        """
        if self.solution is None:
            raise RuntimeError("Card's solution is not present")

        self.image.encrypt(self.solution)

    def decrypt_by_solution(self) -> bool:
        """
        Attempt to decrypt the card's image with the card's solution and return whether succeeded

        Raises:
            RuntimeError: Card's solution is not present

        Returns:
            bool: Whether the solution was right and the decryption succeeded
        """
        if self.solution is None:
            raise RuntimeError("Card's solution is not present")

        return self.image.decrypt(self.solution)
