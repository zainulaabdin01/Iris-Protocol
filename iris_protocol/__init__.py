"""
IRIS Protocol - Image-based Randomized Information Security

A cryptographically secure stream cipher that derives encryption keys
from image data using SHA-256 hashing and HMAC-based stream generation.

Usage:
    from iris_protocol import IRISCipher, generate_key_image
    
    cipher = IRISCipher("key_image.png")
    ciphertext = cipher.encrypt(b"secret data")
    plaintext = cipher.decrypt(ciphertext)
"""

from .cipher import IRISCipher
from .key import KeyDerivation, generate_key_image
from .stream import StreamGenerator
from .utils import format_size, format_time

__version__ = "1.0.0"
__author__ = "IRIS Protocol"
__all__ = [
    "IRISCipher",
    "KeyDerivation", 
    "generate_key_image",
    "StreamGenerator",
    "format_size",
    "format_time",
]
