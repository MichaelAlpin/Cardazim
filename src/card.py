"""
The Card implementation code
"""

from __future__ import annotations


class Card:
    """
    The class responsible for maintaining game cards containing a riddle
    """
    def __init__(self, name: str, creator: str, image: CryptoImage, riddle: str,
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
    def create_from_path(cls, name: str, creator: str, path: str | PathLike, riddle: str,
                         solution: str) -> Card:
        """
        Returns a new Card object with given card name, creator, image, riddle and solution

        Args:
            name (str): The card name
            creator (str): The card creator
            path (str | PathLike): The path of the card image
            riddle (str): The card riddle
            solution (str): The card riddle's solution

        Raises:
            NotImplementedError: _description_

        Returns:
            Card: The new card created
        """
        raise NotImplementedError()

    def serialize(self) -> bytes:
        """
        Returns a byte sequence representing the card in the following format:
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
            NotImplementedError: _description_

        Returns:
            bytes: The sequence representing the card
        """
        raise NotImplementedError()

    @classmethod
    def deserialize(cls, data: bytes) -> Card:
        """
        Returns a new Card object from the given data sequence in the following format:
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

        Args:
            data (bytes): The card data sequence

        Raises:
            NotImplementedError: _description_

        Returns:
            Card: The new Card object
        """
        raise NotImplementedError()
