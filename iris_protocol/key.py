"""
IRIS Protocol - Key Derivation Module

Handles image loading, hashing, and cryptographic key derivation.
The image is treated as an entropy source - its pixel data is hashed
using SHA-256 to produce a uniform 256-bit master key.
"""

from pathlib import Path
from typing import Union, Dict
import hashlib
import hmac
import struct
import secrets

from PIL import Image


# Supported image formats
SUPPORTED_FORMATS = {'.png', '.bmp', '.tiff', '.tif', '.jpg', '.jpeg', '.webp'}


class KeyDerivation:
    """
    Derives cryptographic keys from image data.
    
    The image is hashed using SHA-256 to extract pure entropy,
    destroying any patterns present in the original pixel data.
    Additional subkeys are derived using HKDF-like expansion.
    """
    
    KEY_SIZE = 32  # 256 bits
    MIN_WIDTH = 32  # Minimum image width in pixels
    MIN_HEIGHT = 32  # Minimum image height in pixels
    MIN_TOTAL_PIXELS = MIN_WIDTH * MIN_HEIGHT  # Minimum total pixels
    
    def __init__(self, image_path: Union[str, Path]):
        """
        Initialize key derivation from an image.
        
        Args:
            image_path: Path to key image file
            
        Raises:
            FileNotFoundError: If image doesn't exist
            ValueError: If image format not supported or too small
        """
        self.image_path = Path(image_path)
        
        if not self.image_path.exists():
            raise FileNotFoundError(f"Key image not found: {image_path}")
        
        suffix = self.image_path.suffix.lower()
        if suffix not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported image format: {suffix}. "
                f"Supported: {', '.join(sorted(SUPPORTED_FORMATS))}"
            )
        
        self._derive_keys()
    
    def _derive_keys(self) -> None:
        """Load image and derive all keys."""
        # Load image data
        with Image.open(self.image_path) as img:
            img = img.convert('RGB')
            self.width = img.width
            self.height = img.height
            self.total_pixels = self.width * self.height
            
            # Check minimum image size
            if self.width < self.MIN_WIDTH or self.height < self.MIN_HEIGHT:
                raise ValueError(
                    f"Image too small: {self.width}x{self.height}. "
                    f"Minimum size: {self.MIN_WIDTH}x{self.MIN_HEIGHT} pixels"
                )
            
            if self.total_pixels < self.MIN_TOTAL_PIXELS:
                raise ValueError(
                    f"Image has too few pixels: {self.total_pixels}. "
                    f"Minimum: {self.MIN_TOTAL_PIXELS} pixels"
                )
            
            pixel_data = img.tobytes()
        
        # Create master key by hashing image data
        hasher = hashlib.sha256()
        hasher.update(pixel_data)
        hasher.update(struct.pack('>II', self.width, self.height))
        
        self.master_key = hasher.digest()
        
        # Derive subkeys
        self.encryption_key = self._hkdf_expand(b'iris_encryption')
        self.auth_key = self._hkdf_expand(b'iris_authentication')
    
    def _hkdf_expand(self, info: bytes, length: int = None) -> bytes:
        """
        HKDF-Expand: Derive a key from master key.
        
        Args:
            info: Context/application-specific info
            length: Output key length (default: KEY_SIZE)
            
        Returns:
            Derived key bytes
        """
        if length is None:
            length = self.KEY_SIZE
            
        output = b''
        block = b''
        counter = 1
        
        while len(output) < length:
            block = hmac.new(
                self.master_key,
                block + info + bytes([counter]),
                hashlib.sha256
            ).digest()
            output += block
            counter += 1
        
        return output[:length]
    
    def get_key_hash(self) -> str:
        """Get truncated hash of master key for display."""
        return hashlib.sha256(self.master_key).hexdigest()[:16]
    
    def get_info(self) -> Dict:
        """Get key derivation information."""
        return {
            'path': str(self.image_path),
            'dimensions': f"{self.width}x{self.height}",
            'total_pixels': self.total_pixels,
            'key_hash': self.get_key_hash(),
            'key_size_bits': self.KEY_SIZE * 8,
        }


def generate_key_image(
    output_path: Union[str, Path],
    width: int = 256,
    height: int = 256,
    seed: int = None
) -> Path:
    """
    Generate a random key image for use with IRIS Protocol.
    
    Args:
        output_path: Where to save the generated image
        width: Image width in pixels
        height: Image height in pixels
        seed: Optional random seed (for testing only)
        
    Returns:
        Path to generated image
    """
    import random
    
    if seed is not None:
        random.seed(seed)
    else:
        # Use cryptographically secure random
        random.seed(secrets.token_bytes(32))
    
    output_path = Path(output_path)
    
    # Generate random pixels
    pixels = []
    for _ in range(width * height):
        pixels.append((
            random.randint(0, 255),
            random.randint(0, 255),
            random.randint(0, 255)
        ))
    
    # Create and save image
    img = Image.new('RGB', (width, height))
    img.putdata(pixels)
    img.save(output_path, format='PNG')
    
    return output_path
