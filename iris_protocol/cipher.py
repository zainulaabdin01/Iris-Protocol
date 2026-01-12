"""
IRIS Protocol - Main Cipher Module

The core encryption/decryption implementation using image-derived
keys and HMAC-based stream generation with integrity verification.
"""

from pathlib import Path
from typing import Union, Tuple, Optional, Callable
import os
import hmac
import hashlib
import tempfile
import shutil
import threading

from .key import KeyDerivation, SUPPORTED_FORMATS
from .stream import StreamGenerator


class CancellationError(Exception):
    """Raised when an operation is cancelled."""
    pass


class IRISCipher:
    """
    IRIS Protocol Cipher - Image-based Randomized Information Security
    
    A stream cipher that derives cryptographic keys from image data.
    
    Security features:
        - SHA-256 key derivation (no pixel patterns leak)
        - 128-bit unique nonce per encryption
        - HMAC-SHA256 keystream generation
        - HMAC-SHA256 integrity verification (tamper detection)
        - Automatic file extension preservation
        - File overwrite protection
    
    Usage:
        cipher = IRISCipher("key_image.png")
        
        # Encrypt/decrypt bytes
        ciphertext = cipher.encrypt(b"secret")
        plaintext = cipher.decrypt(ciphertext)
        
        # Encrypt/decrypt files
        cipher.encrypt_file("doc.pdf", "doc.pdf.enc")
        cipher.decrypt_file("doc.pdf.enc")  # Creates doc.pdf (original name restored)
    """
    
    MAGIC_HEADER = b'IRIS'
    VERSION = 1
    HMAC_SIZE = 32  # SHA-256 HMAC output size
    
    def __init__(self, key_image_path: Union[str, Path]):
        """
        Initialize the cipher with a key image.
        
        Args:
            key_image_path: Path to image file (PNG, BMP, TIFF, JPEG, WebP)
        """
        self.key_derivation = KeyDerivation(key_image_path)
        self.stream = StreamGenerator(self.key_derivation.encryption_key)
        self._cancellation_event = None  # Set by caller for cancellation support
    
    def set_cancellation_event(self, event: threading.Event):
        """
        Set a cancellation event for this cipher instance.
        
        Args:
            event: threading.Event that will be set when cancellation is requested
        """
        self._cancellation_event = event
    
    def _check_cancellation(self):
        """Check if operation should be cancelled."""
        if self._cancellation_event and self._cancellation_event.is_set():
            raise CancellationError("Operation cancelled by user")
    
    @property
    def nonce_size(self) -> int:
        """Size of nonce in bytes."""
        return StreamGenerator.NONCE_SIZE
    
    def _create_header(self, extension: str, nonce: bytes) -> bytes:
        """
        Create encrypted file header.
        
        Format:
            - 4 bytes: Magic 'IRIS'
            - 1 byte: Version
            - 16 bytes: Nonce
            - 1 byte: Extension length
            - N bytes: Extension string
        """
        # Validate and encode extension safely
        try:
            ext_bytes = extension.encode('utf-8')[:255]
        except (UnicodeEncodeError, AttributeError):
            ext_bytes = b''  # Fallback to empty extension
        
        header = bytearray()
        header.extend(self.MAGIC_HEADER)
        header.append(self.VERSION)
        header.extend(nonce)
        header.append(len(ext_bytes))
        header.extend(ext_bytes)
        
        return bytes(header)
    
    def _parse_header(self, data: bytes) -> Tuple[str, bytes, int]:
        """
        Parse encrypted file header with error handling.
        
        Returns:
            Tuple of (extension, nonce, header_length)
        
        Raises:
            ValueError: If header is invalid or corrupted
        """
        min_length = 4 + 1 + 16 + 1  # magic + version + nonce + ext_len
        
        if len(data) < min_length:
            raise ValueError("Invalid IRIS file: too short")
        
        if data[:4] != self.MAGIC_HEADER:
            raise ValueError("Invalid IRIS file: wrong magic header")
        
        version = data[4]
        if version > self.VERSION:
            raise ValueError(f"Unsupported IRIS version: {version}")
        
        nonce = data[5:21]
        ext_len = data[21]
        
        # Validate extension length
        if ext_len > 255:
            raise ValueError("Invalid IRIS file: extension length too large")
        
        if len(data) < min_length + ext_len:
            raise ValueError("Invalid IRIS file: truncated header")
        
        # Decode extension with error handling
        try:
            extension = data[22:22 + ext_len].decode('utf-8')
        except UnicodeDecodeError:
            # Fallback: use empty extension if decode fails
            extension = ''
        
        header_length = 22 + ext_len
        
        return extension, nonce, header_length
    
    def _compute_hmac(self, data: bytes, nonce: bytes) -> bytes:
        """
        Compute HMAC-SHA256 for data integrity verification.
        
        Args:
            data: Data to authenticate
            nonce: Nonce used for this encryption
            
        Returns:
            HMAC tag (32 bytes)
        """
        return hmac.new(
            self.key_derivation.auth_key,
            nonce + data,
            hashlib.sha256
        ).digest()
    
    def _verify_hmac(self, data: bytes, nonce: bytes, tag: bytes) -> bool:
        """
        Verify HMAC tag for data integrity.
        
        Args:
            data: Data to verify
            nonce: Nonce used for encryption
            tag: HMAC tag to verify against
            
        Returns:
            True if HMAC is valid, False otherwise
        """
        expected_tag = self._compute_hmac(data, nonce)
        return hmac.compare_digest(expected_tag, tag)
    
    def _validate_encrypted_file(self, file_path: Path) -> Tuple[int, bool]:
        """
        Validate encrypted file structure before decryption.
        
        Args:
            file_path: Path to encrypted file
            
        Returns:
            Tuple of (file_size, is_valid)
        """
        if not file_path.exists():
            return 0, False
        
        file_size = os.path.getsize(file_path)
        
        # Minimum size: nonce (16) + header (at least 22) + HMAC (32) = 70 bytes
        min_size = self.nonce_size + 22 + self.HMAC_SIZE
        if file_size < min_size:
            return file_size, False
        
        # Basic structure check: file must have nonce, encrypted data, and HMAC tag
        # We'll do full validation (including magic header check) during actual decryption
        try:
            with open(file_path, 'rb') as f:
                nonce = f.read(self.nonce_size)
                if len(nonce) < self.nonce_size:
                    return file_size, False
                
                # Check that file has enough data for header + HMAC
                remaining = file_size - self.nonce_size
                if remaining < 22 + self.HMAC_SIZE:
                    return file_size, False
                
        except (IOError, OSError):
            return file_size, False
        
        return file_size, True
    
    def _handle_file_overwrite(self, output_path: Path) -> Path:
        """
        Handle file overwrite protection.
        
        Args:
            output_path: Desired output path
            
        Returns:
            Final output path (may be modified if file exists)
            
        Raises:
            FileExistsError: If file exists and cannot be handled
        """
        if not output_path.exists():
            return output_path
        
        # Generate unique filename by appending number
        base = output_path.stem
        suffix = output_path.suffix
        parent = output_path.parent
        counter = 1
        
        while True:
            new_name = f"{base}_{counter}{suffix}"
            new_path = parent / new_name
            if not new_path.exists():
                return new_path
            counter += 1
            
            # Prevent infinite loop
            if counter > 1000:
                raise FileExistsError(
                    f"Cannot create unique filename for {output_path}. "
                    f"Too many existing files."
                )
    
    def encrypt(self, plaintext: bytes, nonce: bytes = None) -> bytes:
        """
        Encrypt plaintext bytes.
        
        Args:
            plaintext: Data to encrypt
            nonce: Optional nonce (auto-generated if not provided)
            
        Returns:
            Nonce + ciphertext + HMAC tag
        """
        if not plaintext:
            return b''
        
        if nonce is None:
            nonce = StreamGenerator.generate_nonce()
        
        # Generate keystream and XOR
        keystream = self.stream.generate(nonce, len(plaintext))
        ciphertext = bytearray(len(plaintext))
        
        for i, (p, k) in enumerate(zip(plaintext, keystream)):
            ciphertext[i] = p ^ k
        
        ciphertext_bytes = bytes(ciphertext)
        
        # Compute HMAC for integrity
        hmac_tag = self._compute_hmac(ciphertext_bytes, nonce)
        
        return nonce + ciphertext_bytes + hmac_tag
    
    def decrypt(self, ciphertext: bytes) -> bytes:
        """
        Decrypt ciphertext bytes with integrity verification.
        
        Args:
            ciphertext: Nonce + encrypted data + HMAC tag
            
        Returns:
            Decrypted plaintext
            
        Raises:
            ValueError: If HMAC verification fails (tampered data)
        """
        min_size = self.nonce_size + self.HMAC_SIZE
        if len(ciphertext) < min_size:
            return b''
        
        nonce = ciphertext[:self.nonce_size]
        data_with_tag = ciphertext[self.nonce_size:]
        
        # Extract HMAC tag and ciphertext
        ciphertext_data = data_with_tag[:-self.HMAC_SIZE]
        hmac_tag = data_with_tag[-self.HMAC_SIZE:]
        
        # Verify integrity
        if not self._verify_hmac(ciphertext_data, nonce, hmac_tag):
            raise ValueError("HMAC verification failed: File may be corrupted or tampered with")
        
        # Generate same keystream and XOR
        keystream = self.stream.generate(nonce, len(ciphertext_data))
        plaintext = bytearray(len(ciphertext_data))
        
        for i, (c, k) in enumerate(zip(ciphertext_data, keystream)):
            plaintext[i] = c ^ k
        
        return bytes(plaintext)
    
    def encrypt_file(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path] = None,
        progress_callback: Callable[[int, int], None] = None,
        chunk_size: int = 65536,
        overwrite: bool = False
    ) -> Tuple[int, str]:
        """
        Encrypt a file with automatic extension preservation and integrity protection.
        
        Args:
            input_path: Path to file to encrypt
            output_path: Output path (default: input_path + '.enc')
            progress_callback: Optional callback(bytes_done, total_bytes)
            chunk_size: Processing chunk size
            overwrite: If False, auto-rename if output exists
            
        Returns:
            Tuple of (bytes_processed, output_path)
        """
        input_path = Path(input_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        if output_path is None:
            output_path = input_path.parent / f"{input_path.name}.enc"
        else:
            output_path = Path(output_path)
        
        # Handle file overwrite protection
        if not overwrite:
            output_path = self._handle_file_overwrite(output_path)
        
        # Generate nonce and create header
        nonce = StreamGenerator.generate_nonce()
        extension = input_path.suffix.lower()
        header = self._create_header(extension, nonce)
        
        file_size = os.path.getsize(input_path)
        total_size = len(header) + file_size
        
        # Create keystream generator for entire file
        keystream = self.stream.generate(nonce, total_size)
        
        # Encrypt header
        encrypted_header = bytearray(len(header))
        for i, (h, k) in enumerate(zip(header, keystream)):
            encrypted_header[i] = h ^ k
        
        bytes_processed = 0
        
        # Use temporary file for atomic operation
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=output_path.parent,
                delete=False,
                suffix='.tmp'
            ) as temp_file:
                temp_path = Path(temp_file.name)
                
                with open(input_path, 'rb') as infile:
                    # Write nonce (unencrypted) and encrypted header
                    temp_file.write(nonce)
                    temp_file.write(encrypted_header)
                    
                    # Encrypt file contents
                    while True:
                        self._check_cancellation()  # Check for cancellation
                        
                        chunk = infile.read(chunk_size)
                        if not chunk:
                            break
                        
                        encrypted_chunk = bytearray(len(chunk))
                        for i, byte in enumerate(chunk):
                            encrypted_chunk[i] = byte ^ next(keystream)
                        
                        temp_file.write(encrypted_chunk)
                        bytes_processed += len(chunk)
                        
                        # Call progress callback with accurate progress (file content only)
                        if progress_callback:
                            try:
                                progress_callback(bytes_processed, file_size)
                            except Exception:
                                # Don't let callback errors break encryption
                                pass
                
                # Compute HMAC for entire encrypted data (header + content)
                temp_file.seek(self.nonce_size)  # Skip nonce
                encrypted_data = temp_file.read()
                hmac_tag = self._compute_hmac(encrypted_data, nonce)
                temp_file.write(hmac_tag)
            
            # Atomically move temp file to final location
            shutil.move(str(temp_path), str(output_path))
            
        except Exception:
            # Clean up temp file on error
            if temp_path and temp_path.exists():
                try:
                    temp_path.unlink()
                except Exception:
                    pass
            raise
        
        return bytes_processed, str(output_path)
    
    def decrypt_file(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path] = None,
        progress_callback: Callable[[int, int], None] = None,
        chunk_size: int = 65536,
        overwrite: bool = False
    ) -> Tuple[int, str]:
        """
        Decrypt a file with automatic extension restoration and integrity verification.
        
        Args:
            input_path: Path to encrypted .enc file
            output_path: Output path (auto-generated if None)
            progress_callback: Optional callback(bytes_done, total_bytes)
            chunk_size: Processing chunk size
            overwrite: If False, auto-rename if output exists
            
        Returns:
            Tuple of (bytes_processed, output_path)
            
        Raises:
            ValueError: If file is invalid or HMAC verification fails
        """
        input_path = Path(input_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # Validate encrypted file structure
        file_size, is_valid = self._validate_encrypted_file(input_path)
        if not is_valid:
            raise ValueError(
                f"Invalid encrypted file: File may be corrupted, too small, "
                f"or not an IRIS encrypted file. Size: {file_size} bytes"
            )
        
        # Read nonce first
        with open(input_path, 'rb') as f:
            nonce = f.read(self.nonce_size)
            if len(nonce) < self.nonce_size:
                raise ValueError("Invalid IRIS file: file too short for nonce")
        
        # Read entire encrypted data for HMAC verification first
        with open(input_path, 'rb') as f:
            f.seek(self.nonce_size)  # Skip nonce
            encrypted_data_with_tag = f.read()
        
        # Extract HMAC tag and encrypted data
        if len(encrypted_data_with_tag) < self.HMAC_SIZE:
            raise ValueError("Invalid IRIS file: missing HMAC tag")
        
        encrypted_data = encrypted_data_with_tag[:-self.HMAC_SIZE]
        hmac_tag = encrypted_data_with_tag[-self.HMAC_SIZE:]
        
        # Verify integrity before decryption
        if not self._verify_hmac(encrypted_data, nonce, hmac_tag):
            raise ValueError(
                "HMAC verification failed: File may be corrupted or tampered with. "
                "Decryption aborted for security."
            )
        
        # Generate output path first (we'll get extension after decrypting header)
        # For now, use a placeholder - we'll update it after parsing header
        temp_output_path = None
        if output_path is None:
            base_name = input_path.stem
            if base_name.endswith('.enc'):
                base_name = base_name[:-4]
            temp_output_path = input_path.parent / f"{base_name}_temp"
        else:
            temp_output_path = Path(output_path)
        
        # Decrypt header to get extension - use first part of continuous keystream
        data_size = len(encrypted_data)
        keystream = self.stream.generate(nonce, data_size)  # One continuous keystream
        
        # Decrypt header to get extension - we need to parse it first to know the length
        # Read enough bytes to parse header (minimum 22, but read 256 to be safe)
        encrypted_header = encrypted_data[:256]
        decrypted_header = bytearray(len(encrypted_header))
        header_keystream_bytes = [next(keystream) for _ in range(len(encrypted_header))]
        for i, (e, k) in enumerate(zip(encrypted_header, header_keystream_bytes)):
            decrypted_header[i] = e ^ k
        
        try:
            extension, _, header_length = self._parse_header(bytes(decrypted_header))
        except ValueError as e:
            raise ValueError(f"Invalid IRIS file header: {e}")
        
        # Important: We consumed 256 bytes from keystream, but only header_length bytes
        # are actually part of the header. We need to re-generate keystream and only
        # consume header_length bytes to keep it in sync.
        # Re-generate keystream and consume only header_length bytes
        keystream = self.stream.generate(nonce, data_size)  # Reset
        encrypted_header = encrypted_data[:header_length]
        decrypted_header = bytearray(len(encrypted_header))
        for i, (e, k) in enumerate(zip(encrypted_header, keystream)):
            decrypted_header[i] = e ^ k
        
        # Verify we got the right header
        parsed_ext, _, parsed_hlen = self._parse_header(bytes(decrypted_header))
        extension, header_length = parsed_ext, parsed_hlen
        
        # Now set proper output path with extension
        if output_path is None:
            # Start from the original filename and strip a trailing ".enc" if present
            base_name = input_path.name
            if base_name.endswith('.enc'):
                base_name = base_name[:-4]  # remove the trailing .enc only

            # Avoid double extensions: only append if not already present
            if extension and not base_name.lower().endswith(extension.lower()):
                base_name = f"{base_name}{extension}"

            output_path = input_path.parent / base_name
        else:
            output_path = Path(output_path)
            if not output_path.suffix and extension:
                output_path = output_path.with_suffix(extension)
        
        # Handle file overwrite protection
        if not overwrite:
            output_path = self._handle_file_overwrite(output_path)
        
        bytes_processed = 0
        
        # Use temporary file for atomic operation
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(
                dir=output_path.parent,
                delete=False,
                suffix='.tmp'
            ) as temp_file:
                temp_path = Path(temp_file.name)
                
                # Decrypt data - keystream already consumed header_length bytes above
                # So we skip those bytes in the encrypted_data when writing output
                encrypted_bytes = memoryview(encrypted_data)
                offset = header_length  # Start after header (keystream already consumed header bytes)
                
                # Calculate actual content size (excluding header, but data_size already excludes HMAC)
                # data_size = len(encrypted_data) which is the encrypted data without HMAC tag
                # So content_size = data_size - header_length
                content_size = data_size - header_length
                content_bytes_processed = 0
                
                while offset < data_size:
                    self._check_cancellation()  # Check for cancellation
                    
                    chunk_size_actual = min(chunk_size, data_size - offset)
                    chunk_data = encrypted_bytes[offset:offset + chunk_size_actual]
                    
                    decrypted_chunk = bytearray(len(chunk_data))
                    for i, byte in enumerate(chunk_data):
                        decrypted_chunk[i] = byte ^ next(keystream)
                    
                    # Write decrypted content (we're already past header)
                    temp_file.write(decrypted_chunk)
                    content_bytes_processed += len(decrypted_chunk)
                    bytes_processed += len(chunk_data)
                    
                    # Call progress callback with accurate progress (content only, excluding header/HMAC)
                    if progress_callback:
                        try:
                            progress_callback(content_bytes_processed, content_size)
                        except Exception:
                            pass
                    
                    offset += chunk_size_actual
            
            # Atomically move temp file to final location
            shutil.move(str(temp_path), str(output_path))
            
        except Exception:
            # Clean up temp file on error
            if temp_path and temp_path.exists():
                try:
                    temp_path.unlink()
                except Exception:
                    pass
            raise
        
        return bytes_processed, str(output_path)
    
    def get_file_info(self, encrypted_path: Union[str, Path]) -> dict:
        """
        Get information about an encrypted file without decrypting.
        
        Args:
            encrypted_path: Path to .enc file
            
        Returns:
            Dict with file metadata
            
        Raises:
            ValueError: If file is invalid
        """
        encrypted_path = Path(encrypted_path)
        
        # Validate file first
        file_size, is_valid = self._validate_encrypted_file(encrypted_path)
        if not is_valid:
            raise ValueError("Invalid IRIS encrypted file")
        
        with open(encrypted_path, 'rb') as f:
            nonce = f.read(self.nonce_size)
            encrypted_header = f.read(256)
        
        keystream = self.stream.generate(nonce, len(encrypted_header))
        decrypted_header = bytearray(len(encrypted_header))
        for i, (e, k) in enumerate(zip(encrypted_header, keystream)):
            decrypted_header[i] = e ^ k
        
        try:
            extension, _, header_length = self._parse_header(bytes(decrypted_header))
        except ValueError as e:
            raise ValueError(f"Invalid file header: {e}")
        
        return {
            'original_extension': extension,
            'encrypted_size': file_size,
            'nonce': nonce.hex(),
            'has_hmac': True,
        }
    
    def get_key_info(self) -> dict:
        """Get information about the cipher key."""
        info = self.key_derivation.get_info()
        info['protocol'] = 'IRIS'
        info['version'] = self.VERSION
        info['hmac_enabled'] = True
        return info
