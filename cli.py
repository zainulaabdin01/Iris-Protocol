#!/usr/bin/env python3
"""
IRIS Protocol - Command Line Interface

Encrypt and decrypt files using the IRIS Protocol from the command line.

Usage:
    python cli.py encrypt -k key.png -i secret.txt -o secret.enc
    python cli.py decrypt -k key.png -i secret.enc -o secret.txt
    python cli.py genkey -o my_key.png --size 512x512
    python cli.py info -k key.png
    python cli.py inspect -i encrypted.enc -k key.png
"""

import argparse
import sys
import time
from pathlib import Path

from iris_protocol import IRISCipher, generate_key_image, format_size, format_time


def print_header():
    """Print the IRIS Protocol header."""
    print()
    print("  ╦╦═╗╦╔═╗  ╔═╗╦═╗╔═╗╔╦╗╔═╗╔═╗╔═╗╦  ")
    print("  ║╠╦╝║╚═╗  ╠═╝╠╦╝║ ║ ║ ║ ║║  ║ ║║  ")
    print("  ╩╩╚═╩╚═╝  ╩  ╩╚═╚═╝ ╩ ╚═╝╚═╝╚═╝╩═╝")
    print("  Image-based Randomized Information Security")
    print()


def cmd_encrypt(args):
    """Handle encrypt command."""
    print(f"[*] Loading key image: {args.key}")
    
    try:
        cipher = IRISCipher(args.key)
        info = cipher.get_key_info()
        print(f"[+] Key loaded: {info['dimensions']} ({info['total_pixels']:,} pixels)")
        print(f"    Key hash: {info['key_hash']}...")
    except Exception as e:
        print(f"[!] Error loading key: {e}")
        return 1
    
    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else None
    
    if not input_path.exists():
        print(f"[!] Input file not found: {input_path}")
        return 1
    
    file_size = input_path.stat().st_size
    print(f"[*] Encrypting: {input_path} ({format_size(file_size)})")
    
    start = time.time()
    
    try:
        bytes_done, output = cipher.encrypt_file(
            input_path, output_path, overwrite=args.overwrite
        )
        elapsed = time.time() - start
        speed = bytes_done / elapsed if elapsed > 0 else 0
        
        print(f"[+] Encryption complete!")
        print(f"    Output: {output}")
        print(f"    Time: {format_time(elapsed)} ({format_size(speed)}/s)")
        if output != str(output_path):
            print(f"    Note: File renamed to avoid overwrite")
        return 0
        
    except FileExistsError as e:
        print(f"[!] Output file exists: {e}")
        print(f"    Use --overwrite flag to overwrite existing files")
        return 1
    except Exception as e:
        print(f"[!] Encryption failed: {e}")
        return 1


def cmd_decrypt(args):
    """Handle decrypt command."""
    print(f"[*] Loading key image: {args.key}")
    
    try:
        cipher = IRISCipher(args.key)
        info = cipher.get_key_info()
        print(f"[+] Key loaded: {info['dimensions']} ({info['total_pixels']:,} pixels)")
    except Exception as e:
        print(f"[!] Error loading key: {e}")
        return 1
    
    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else None
    
    if not input_path.exists():
        print(f"[!] Input file not found: {input_path}")
        return 1
    
    file_size = input_path.stat().st_size
    print(f"[*] Decrypting: {input_path} ({format_size(file_size)})")
    
    start = time.time()
    
    try:
        bytes_done, output = cipher.decrypt_file(
            input_path, output_path, overwrite=args.overwrite
        )
        elapsed = time.time() - start
        speed = bytes_done / elapsed if elapsed > 0 else 0
        
        print(f"[+] Decryption complete!")
        print(f"    Output: {output}")
        print(f"    Time: {format_time(elapsed)} ({format_size(speed)}/s)")
        if output != str(output_path) if output_path else True:
            if output_path and output != str(output_path):
                print(f"    Note: File renamed to avoid overwrite")
        return 0
        
    except ValueError as e:
        if 'HMAC' in str(e) or 'tampered' in str(e).lower():
            print(f"[!] SECURITY ERROR: Integrity check failed!")
            print(f"    {e}")
            print(f"    The file may be corrupted or tampered with.")
            print(f"    Decryption aborted for security.")
        elif 'Invalid' in str(e):
            print(f"[!] Invalid encrypted file: {e}")
        else:
            print(f"[!] Decryption failed: {e}")
        return 1
    except FileExistsError as e:
        print(f"[!] Output file exists: {e}")
        print(f"    Use --overwrite flag to overwrite existing files")
        return 1
    except Exception as e:
        print(f"[!] Decryption failed: {e}")
        return 1


def cmd_genkey(args):
    """Handle key generation command."""
    try:
        width, height = map(int, args.size.lower().split('x'))
    except ValueError:
        print("[!] Invalid size format. Use WIDTHxHEIGHT (e.g., 256x256)")
        return 1
    
    if width <= 0 or height <= 0:
        print("[!] Dimensions must be positive")
        return 1
    
    output_path = Path(args.output)
    
    print(f"[*] Generating random key image...")
    print(f"    Dimensions: {width}x{height}")
    print(f"    Total pixels: {width * height:,}")
    print(f"    Key entropy: {format_size(width * height * 3)}")
    
    try:
        generate_key_image(output_path, width, height)
        print(f"[+] Key image generated: {output_path}")
        return 0
    except Exception as e:
        print(f"[!] Generation failed: {e}")
        return 1


def cmd_info(args):
    """Handle key info command."""
    print(f"[*] Analyzing key image: {args.key}")
    
    try:
        cipher = IRISCipher(args.key)
        info = cipher.get_key_info()
        
        print()
        print("  Key Image Analysis")
        print("  " + "─" * 40)
        print(f"  Path:        {info['path']}")
        print(f"  Dimensions:  {info['dimensions']}")
        print(f"  Pixels:      {info['total_pixels']:,}")
        print(f"  Key Size:    {info['key_size_bits']} bits")
        print(f"  Key Hash:    {info['key_hash']}...")
        print(f"  Protocol:    {info['protocol']} v{info['version']}")
        print()
        
        return 0
        
    except Exception as e:
        print(f"[!] Error: {e}")
        return 1


def cmd_inspect(args):
    """Handle encrypted file inspection."""
    print(f"[*] Inspecting encrypted file: {args.input}")
    
    try:
        cipher = IRISCipher(args.key)
        file_info = cipher.get_file_info(args.input)
        
        print()
        print("  Encrypted File Info")
        print("  " + "─" * 40)
        print(f"  Original extension:  {file_info['original_extension']}")
        print(f"  Encrypted size:      {format_size(file_info['encrypted_size'])}")
        print(f"  Nonce:               {file_info['nonce'][:32]}...")
        print()
        
        return 0
        
    except Exception as e:
        print(f"[!] Error: {e}")
        return 1


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="IRIS Protocol - Image-based Encryption",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Generate a key:
    python cli.py genkey -o secret_key.png --size 512x512

  Encrypt a file:
    python cli.py encrypt -k secret_key.png -i document.pdf

  Decrypt a file:
    python cli.py decrypt -k secret_key.png -i document.pdf.enc

  View key info:
    python cli.py info -k secret_key.png

  Inspect encrypted file:
    python cli.py inspect -i encrypted.enc -k secret_key.png
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command')
    
    # Encrypt
    enc = subparsers.add_parser('encrypt', help='Encrypt a file')
    enc.add_argument('-k', '--key', required=True, help='Key image path')
    enc.add_argument('-i', '--input', required=True, help='Input file path')
    enc.add_argument('-o', '--output', help='Output file path (default: input.enc)')
    enc.add_argument('--overwrite', action='store_true',
                     help='Overwrite existing output file (default: auto-rename)')
    enc.set_defaults(func=cmd_encrypt)
    
    # Decrypt
    dec = subparsers.add_parser('decrypt', help='Decrypt a file')
    dec.add_argument('-k', '--key', required=True, help='Key image path')
    dec.add_argument('-i', '--input', required=True, help='Input file path')
    dec.add_argument('-o', '--output', help='Output file path (auto-detected)')
    dec.add_argument('--overwrite', action='store_true',
                     help='Overwrite existing output file (default: auto-rename)')
    dec.set_defaults(func=cmd_decrypt)
    
    # Generate key
    gen = subparsers.add_parser('genkey', help='Generate a key image')
    gen.add_argument('-o', '--output', required=True, help='Output image path')
    gen.add_argument('--size', default='256x256', help='Image size WIDTHxHEIGHT')
    gen.set_defaults(func=cmd_genkey)
    
    # Key info
    info = subparsers.add_parser('info', help='Show key image info')
    info.add_argument('-k', '--key', required=True, help='Key image path')
    info.set_defaults(func=cmd_info)
    
    # Inspect encrypted file
    insp = subparsers.add_parser('inspect', help='Inspect encrypted file')
    insp.add_argument('-i', '--input', required=True, help='Encrypted file path')
    insp.add_argument('-k', '--key', required=True, help='Key image path')
    insp.set_defaults(func=cmd_inspect)
    
    args = parser.parse_args()
    
    print_header()
    
    if args.command is None:
        parser.print_help()
        return 0
    
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
