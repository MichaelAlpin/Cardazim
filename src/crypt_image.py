"""
The implementation of the graphic encryption mechanics
"""

from __future__ import annotations

import hashlib
import os

import PIL.Image
from Crypto.Cipher import AES


class CryptImage:
    """
    The CryptImage class responsible for images encryption & decryption
    """
    def __init__(self, image: PIL.Image.Image) -> None:
        self.image = image
        self.key_hash = None

    @classmethod
    def create_from_path(cls, path: str | os.PathLike) -> CryptImage:
        """
        Return a new unencrypted CryptImage object with new image from the given path

        Args:
            path (str | os.PathLike): The image file path

        Returns:
            CryptImage: The new CryptImage object
        """
        with PIL.Image.open(path) as im:
            return CryptImage(im.convert("RGB"))

    def encrypt(self, key: str) -> None:
        """
        Encrypt the image by performing AES with the sha256 hash of the given key

        Args:
            key (str): The key for the encryption

        Raises:
            RuntimeError: Image is already encrypted
        """
        if self.key_hash is not None:
            raise RuntimeError("Image is already encrypted")

        # Apply sha256 2 times
        hash_object = hashlib.sha256(key.encode("utf-8"))
        encryption_key = hash_object.digest()

        hash_object = hashlib.sha256(encryption_key)
        self.key_hash = hash_object.digest()

        # Encrypt the image
        cipher = AES.new(encryption_key, AES.MODE_EAX, nonce=b'arazim')
        self.image.frombytes(cipher.encrypt(self.image.tobytes()))

    def decrypt(self, key: str) -> bool:
        """
        Check whether the given decryption key is correct and decrypt the image if it is

        Args:
            key (str): The key for the decryption

        Raises:
            RuntimeError: The image is not encrypted

        Returns:
            bool: Whether the given key was correct and decryption was performed
        """
        if self.key_hash is None:
            raise RuntimeError("The image is not encrypted")

        # Apply sha256 2 times
        hash_object = hashlib.sha256(key.encode("utf-8"))
        decryption_key = hash_object.digest()

        hash_object = hashlib.sha256(decryption_key)
        given_key_hash = hash_object.digest()

        # Check the key validity
        if given_key_hash != self.key_hash:
            return False

        # Decrypt
        cipher = AES.new(decryption_key, AES.MODE_EAX, nonce=b'arazim')
        self.image.frombytes(cipher.decrypt(self.image.tobytes()))
        self.key_hash = None

        return True

    def get_size(self) -> tuple[int, int]:
        """
        Return the size of the image

        Returns:
            tuple[int, int]: The width & height of the image
        """
        return self.image.size

    def get_key_hash(self) -> bytes | None:
        """
        Return the key hash used for the image
        """
        return self.key_hash

    def set_key_hash(self, key: bytes | None) -> None:
        """
        Set the key hash of the image
        """
        self.key_hash = key

    def to_bytes(self) -> bytes:
        """
        Return the data of the image in bytes
        """
        return self.image.tobytes()

    def from_bytes(self, data: bytes) -> None:
        """
        Load the image with new pixel data from the given bytes object
        """
        self.image.frombytes(data)
        self.image = self.image.convert("RGB")
