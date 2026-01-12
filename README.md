<div align="center">

# IRIS Protocol

**Image-based Randomized Information Security**

A cryptographically secure stream cipher that derives encryption keys from image data.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
  - [GUI Application](#gui-application)
  - [Command Line Interface](#command-line-interface)
- [Security Features](#security-features)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Supported Formats](#supported-formats)
- [Troubleshooting](#troubleshooting)
- [Security Notice](#security-notice)
- [License](#license)

---

## Overview

IRIS Protocol is a symmetric stream cipher that uses image data as the source of cryptographic entropy. Instead of traditional password-based encryption, IRIS derives keys from image files, making it unique and visually intuitive.

The protocol uses industry-standard cryptographic primitives:
- **SHA-256** for key derivation (destroys pixel patterns)
- **HMAC-SHA256** for keystream generation
- **HMAC-SHA256** for integrity verification (tamper detection)
- **128-bit nonces** for uniqueness

---

## Features

### 🔐 Security
- **SHA-256 Key Derivation** - Images are hashed to extract pure entropy, eliminating pixel pattern leakage
- **HMAC Integrity Verification** - Detects file tampering and corruption
- **Unique Nonce Per File** - Same file encrypted twice produces completely different output
- **HMAC-SHA256 Stream Cipher** - Cryptographically secure keystream generation
- **Atomic File Operations** - Prevents partial/corrupted files on crashes

### 🎨 User Experience
- **Modern GUI** - Beautiful dark-themed interface built with CustomTkinter
- **Real-time Progress** - Live encryption/decryption progress with speed and time estimates
- **Automatic Extension Handling** - Original file extensions are preserved and auto-restored
- **File Overwrite Protection** - Automatically renames output files to prevent data loss
- **Cancellation Support** - Cancel long-running operations safely
- **Key Image Preview** - Visual preview of selected key images

### 🛠️ Technical
- **Chunk-based Processing** - Memory-efficient handling of large files
- **Thread-safe Operations** - Non-blocking UI during encryption/decryption
- **Error Handling** - Comprehensive error messages and recovery
- **Minimum Image Size Check** - Ensures sufficient entropy (32×32 pixels minimum)

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone or Download

```bash
# If using git
git clone https://github.com/zainulaabdin01/Iris-Protocol
cd Iris Protocol

# Or download and extract the project
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `Pillow>=10.0.0` - Image processing
- `customtkinter>=5.2.0` - Modern GUI framework

### Step 3: Verify Installation

```bash
python -c "from iris_protocol import IRISCipher; print('IRIS Protocol installed successfully!')"
```

---

## Quick Start

### 1. Generate a Key Image

```bash
python cli.py genkey -o my_key.png --size 256x256
```

### 2. Encrypt a File

**GUI:**
```bash
python main.py
# Select key image → Select file → Click "START ENCRYPTION"
```

**CLI:**
```bash
python cli.py encrypt -k my_key.png -i document.pdf
```

### 3. Decrypt a File

**GUI:**
```bash
python main.py
# Select key image → Select encrypted file → Click "START DECRYPTION"
```

**CLI:**
```bash
python cli.py decrypt -k my_key.png -i document.pdf.enc
```

---

## Usage

### GUI Application

Launch the graphical interface:

```bash
python main.py
```

#### Features:
- **Key Selection**: Browse and preview key images
- **File Selection**: Choose input and output files
- **Mode Toggle**: Switch between encryption and decryption
- **Progress Tracking**: Real-time progress bar, speed, and time estimates
- **Key Generator**: Built-in tool to generate random key images
- **Statistics**: File size, processed bytes, encryption speed

#### Workflow:
1. Click "Select Key Image" and choose your key image
2. Click "Select Input File" and choose the file to encrypt/decrypt
3. Output path is auto-generated (or specify manually)
4. Toggle mode (Encrypt/Decrypt) if needed
5. Click "START ENCRYPTION" or "START DECRYPTION"
6. Monitor progress in real-time
7. Receive completion notification

### Command Line Interface

#### Generate Key Image

```bash
python cli.py genkey -o key.png --size 512x512
```

Options:
- `-o, --output`: Output image path (required)
- `--size`: Image dimensions in WIDTHxHEIGHT format (default: 256x256)

#### Encrypt File

```bash
python cli.py encrypt -k key.png -i document.pdf [-o output.enc] [--overwrite]
```

Options:
- `-k, --key`: Key image path (required)
- `-i, --input`: Input file to encrypt (required)
- `-o, --output`: Output file path (default: input.enc)
- `--overwrite`: Overwrite existing output file (default: auto-rename)

#### Decrypt File

```bash
python cli.py decrypt -k key.png -i document.pdf.enc [-o output.pdf] [--overwrite]
```

Options:
- `-k, --key`: Key image path (required)
- `-i, --input`: Encrypted file to decrypt (required)
- `-o, --output`: Output file path (auto-detected from header if not specified)
- `--overwrite`: Overwrite existing output file (default: auto-rename)

#### View Key Information

```bash
python cli.py info -k key.png
```

Displays:
- Image dimensions
- Total pixels
- Key hash (truncated)

#### Inspect Encrypted File

```bash
python cli.py inspect -k key.png -i encrypted.enc
```

Shows:
- Original file extension
- Encrypted file size
- Nonce (hex)



---

## Security Features

### Cryptographic Primitives

| Component | Algorithm | Purpose |
|-----------|-----------|---------|
| **Key Derivation** | SHA-256 | Extracts entropy from image, destroys patterns |
| **Keystream** | HMAC-SHA256 (counter mode) | Generates cryptographically secure random stream |
| **Integrity** | HMAC-SHA256 | Verifies file hasn't been tampered with |
| **Nonce** | 128-bit random | Ensures unique ciphertext per encryption |

### Security Properties

✅ **Confidentiality**: Stream cipher with XOR operation  
✅ **Integrity**: HMAC verification detects tampering  
✅ **Uniqueness**: Nonce ensures different output for same input  
✅ **Pattern Destruction**: SHA-256 eliminates pixel correlations  
✅ **Forward Secrecy**: Each encryption uses unique nonce  

### File Format

```
┌─────────────┬──────────────────┬─────────────────────┬───────────┐
│   NONCE     │ ENCRYPTED HEADER │  ENCRYPTED DATA     │  HMAC     │
│ (16 bytes)  │                  │                     │ (32 bytes)│
└─────────────┴──────────────────┴─────────────────────┴───────────┘
```

**Header Structure:**
- Magic bytes: `IRIS` (4 bytes)
- Version: Protocol version (1 byte)
- Nonce: 128-bit random value (16 bytes)
- Extension length: Length of original extension (1 byte)
- Extension: Original file extension (variable)

**Security Guarantees:**
- Header is encrypted with keystream
- HMAC tag authenticates entire encrypted data
- Decryption fails if HMAC verification fails
- File structure validated before decryption

---

## Architecture

### Key Derivation Flow

```
┌─────────────┐
│  KEY IMAGE  │
│  (PNG/BMP/  │
│  JPEG/etc)  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  Load Image → Convert to RGB    │
│  Extract:                       │
│  • Pixel data                   │
│  • Width × Height               │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  SHA-256 Hash:                  │
│  hash(pixel_data ||             │
│        dimensions)              │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  256-bit Master Key             │
└──────┬──────────────────────────┘
       │
       ├─────────────────┬─────────────────┐
       ▼                 ▼                 ▼
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│ Encryption  │  │ Auth Key    │  │ (Future)    │
│ Key (HKDF)  │  │ (HKDF)      │  │             │
└─────────────┘  └─────────────┘  └─────────────┘
```

### Encryption Flow

```
┌─────────────┐
│  PLAINTEXT  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  1. Generate 128-bit nonce      │
│  2. Create header (extension)   │
│  3. Generate keystream          │
│     (HMAC-SHA256 counter mode)  │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  Encrypt:                       │
│  • Header XOR keystream         │
│  • Data XOR keystream           │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  Compute HMAC:                  │
│  HMAC-SHA256(encrypted_data,    │
│              nonce)             │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  Output:                        │
│  nonce || encrypted_header ||   │
│  encrypted_data || HMAC_tag     │
└─────────────────────────────────┘
```

### Decryption Flow

```
┌─────────────┐
│ CIPHERTEXT  │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│  1. Extract nonce (first 16B)   │
│  2. Extract HMAC tag (last 32B) │
│  3. Verify HMAC                 │
│     (abort if invalid)          │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────────────────────────┐
│  4. Generate same keystream     │
│  5. Decrypt header → get ext    │
│  6. Decrypt data                │
└──────┬──────────────────────────┘
       │
       ▼
┌─────────────┐
│  PLAINTEXT  │
│ (original   │
│  filename   │
│  restored)  │
└─────────────┘
```

---

## Project Structure

```
Encryption/
├── iris_protocol/          # Core encryption library
│   ├── __init__.py         # Package exports
│   ├── cipher.py           # IRISCipher class (main encryption logic)
│   ├── key.py              # Key derivation from images
│   ├── stream.py           # HMAC-SHA256 stream generator
│   └── utils.py            # Utility functions (format_size, etc.)
│
├── gui/                     # Graphical user interface
│   ├── __init__.py         # GUI package
│   ├── app.py              # Main application window
│   ├── components.py       # Reusable UI components (StatCard, etc.)
│   ├── dialogs.py          # Dialog windows (Splash, KeyGenerator)
│   └── theme.py            # Colors and fonts
│
├── main.py                 # GUI entry point
├── cli.py                  # Command line interface
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

### Key Components

- **`iris_protocol/cipher.py`**: Main encryption/decryption logic, HMAC verification, file handling
- **`iris_protocol/key.py`**: Image loading, SHA-256 hashing, HKDF key expansion
- **`iris_protocol/stream.py`**: HMAC-SHA256 counter mode keystream generator
- **`gui/app.py`**: Main GUI window, event handling, progress monitoring
- **`gui/components.py`**: Reusable CustomTkinter widgets
- **`cli.py`**: Command-line interface with argparse

---

## Supported Formats

### Key Images
- **PNG** (recommended)
- **BMP**
- **TIFF** / **TIF**
- **JPEG** / **JPG**
- **WebP**

**Requirements:**
- Minimum size: 32×32 pixels
- RGB color mode (automatically converted)
- Filename-independent (same image = same key)

### Encrypted Files
- **Any file type** can be encrypted
- Output extension: `.enc`
- Original extension preserved in encrypted header
- Automatically restored on decryption

---

## Troubleshooting

### Common Issues

#### "Key image too small"
**Solution**: Use an image at least 32×32 pixels. Generate a new key:
```bash
python cli.py genkey -o key.png --size 64x64
```

#### "HMAC verification failed"
**Causes:**
- File was corrupted during transfer
- File was modified or tampered with
- Wrong key image used
- File is not a valid IRIS encrypted file

**Solution**: Verify you're using the correct key image and that the file wasn't corrupted.

#### "Invalid IRIS file"
**Causes:**
- File is not encrypted with IRIS Protocol
- File is corrupted or truncated
- File is too small to be valid

**Solution**: Ensure the file was encrypted with IRIS Protocol and is complete.

#### GUI is unresponsive during encryption
**Solution**: This is normal for very large files. Progress updates are throttled to prevent UI lag. The operation will complete.

#### "File renamed to avoid overwrite"
**Solution**: This is a safety feature. The file was automatically renamed (e.g., `file_1.ext`). Use `--overwrite` flag in CLI to overwrite, or delete the existing file first.

### Performance Tips

- **Large Files**: Use chunk-based processing (default 64KB chunks)
- **Key Images**: Larger images provide more entropy but take longer to process
- **Progress Updates**: Throttled to 10 updates/second to prevent UI lag

---

## Security Notice

⚠️ **Important Security Information**

IRIS Protocol is designed as an **educational and experimental** cryptographic system. While it uses industry-standard cryptographic primitives (SHA-256, HMAC-SHA256), it has **not undergone formal security analysis or cryptographic audit**.

### Recommendations

- ✅ **For Learning**: Excellent for understanding stream ciphers and key derivation
- ✅ **For Personal Use**: Suitable for non-critical personal file encryption
- ⚠️ **For Production**: Consider established, audited libraries like:
  - Python `cryptography` library with AES-GCM
  - `pycryptodome` with AES-256-GCM
  - Other NIST-approved algorithms

### Known Limitations

- No formal security proof
- No resistance analysis against advanced attacks
- Stream cipher (not authenticated encryption by design, though HMAC provides integrity)
- Key derivation not standardized (custom HKDF-like expansion)

### Best Practices

1. **Keep Key Images Secure**: Treat key images like passwords
2. **Backup Keys**: Store key images in secure locations
3. **Verify Integrity**: HMAC verification ensures files aren't tampered with
4. **Use Strong Keys**: Larger key images (256×256 or more) provide more entropy
5. **Test Decryption**: Always verify you can decrypt before deleting originals

---

## Contributing

Contributions are welcome! Areas for improvement:

- Security audits and analysis
- Performance optimizations
- Additional features (folder encryption, key rotation)
- Documentation improvements
- Bug fixes and testing

---

## License

MIT License

Copyright (c) 2025 IRIS Protocol

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## Acknowledgments

- Built with [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) for the modern GUI
- Uses [Pillow](https://python-pillow.org/) for image processing
- Cryptographic primitives from Python's standard library (`hashlib`, `hmac`, `secrets`)

---

<div align="center">

**IRIS Protocol** - Image-based Randomized Information Security

Made with 🔐 for secure file encryption

</div>
