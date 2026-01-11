"""
IRIS Protocol - Utility Functions

Common utilities used across the protocol implementation.
"""

from typing import Generator
import struct


def format_size(size_bytes: int) -> str:
    """
    Format byte size to human readable string.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.50 MB")
    """
    if size_bytes == 0:
        return "0 B"
    
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    
    return f"{size_bytes:.2f} PB"


def format_time(seconds: float) -> str:
    """
    Format seconds to human readable string.
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted string (e.g., "1.5 s", "2m 30s")
    """
    if seconds < 1:
        return f"{seconds * 1000:.0f} ms"
    elif seconds < 60:
        return f"{seconds:.1f} s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"


def rotate_left(value: int, shift: int) -> int:
    """
    Perform 8-bit left rotation.
    
    Args:
        value: Byte value (0-255)
        shift: Number of positions to rotate
        
    Returns:
        Rotated byte value
    """
    shift = shift % 8
    if shift == 0:
        return value
    return ((value << shift) | (value >> (8 - shift))) & 0xFF


def rotate_right(value: int, shift: int) -> int:
    """
    Perform 8-bit right rotation.
    
    Args:
        value: Byte value (0-255)
        shift: Number of positions to rotate
        
    Returns:
        Rotated byte value
    """
    shift = shift % 8
    if shift == 0:
        return value
    return ((value >> shift) | (value << (8 - shift))) & 0xFF


def xor_bytes(data: bytes, keystream: Generator[int, None, None]) -> bytes:
    """
    XOR data with a keystream generator.
    
    Args:
        data: Input bytes
        keystream: Generator yielding key bytes
        
    Returns:
        XORed output bytes
    """
    result = bytearray(len(data))
    for i, byte in enumerate(data):
        result[i] = byte ^ next(keystream)
    return bytes(result)


def chunk_reader(file_path: str, chunk_size: int = 65536) -> Generator[bytes, None, None]:
    """
    Read a file in chunks.
    
    Args:
        file_path: Path to file
        chunk_size: Size of each chunk
        
    Yields:
        File chunks as bytes
    """
    with open(file_path, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            yield chunk
