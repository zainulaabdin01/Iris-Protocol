"""
IRIS Protocol - Stream Generator Module

Generates cryptographically secure keystream using HMAC-SHA256
in counter mode. The stream is deterministic given the same
key and nonce, but unpredictable without knowing the key.
"""

from typing import Generator
import hashlib
import hmac
import struct
import secrets


class StreamGenerator:
    """
    HMAC-based cryptographic stream generator.
    
    Produces an infinite stream of pseudorandom bytes using
    HMAC-SHA256 in counter mode. Each block is computed as:
    
        block[n] = HMAC(key, nonce || counter)
    
    This construction is provably secure under standard assumptions.
    """
    
    NONCE_SIZE = 16   # 128-bit nonce
    BLOCK_SIZE = 32   # SHA-256 output size
    
    def __init__(self, key: bytes):
        """
        Initialize the stream generator with a key.
        
        Args:
            key: Encryption key (should be 32 bytes)
        """
        self.key = key
    
    @classmethod
    def generate_nonce(cls) -> bytes:
        """Generate a random nonce."""
        return secrets.token_bytes(cls.NONCE_SIZE)
    
    def generate(self, nonce: bytes, length: int) -> Generator[int, None, None]:
        """
        Generate a keystream of specified length.
        
        Args:
            nonce: Unique value for this stream (16 bytes)
            length: Number of bytes to generate
            
        Yields:
            Individual keystream bytes
        """
        counter = 0
        generated = 0
        
        while generated < length:
            # Compute HMAC block
            block_input = nonce + struct.pack('>Q', counter)
            block = hmac.new(
                self.key,
                block_input,
                hashlib.sha256
            ).digest()
            
            # Yield bytes from block
            for byte in block:
                if generated >= length:
                    break
                yield byte
                generated += 1
            
            counter += 1
    
    def generate_bytes(self, nonce: bytes, length: int) -> bytes:
        """
        Generate keystream as bytes object.
        
        Args:
            nonce: Unique value for this stream
            length: Number of bytes to generate
            
        Returns:
            Keystream bytes
        """
        return bytes(self.generate(nonce, length))
