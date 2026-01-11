"""
IRIS Protocol - Main Application

The main GUI application window.
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
import queue
import time
import os
from pathlib import Path

from .theme import Colors, Fonts
from .components import (
    StatCard, FileSelector, KeyPreviewCard, 
    ProgressSection, ModeSelector
)
from .dialogs import SplashScreen, KeyGeneratorDialog

from iris_protocol import IRISCipher, format_size, format_time


# Configure CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class IRISApp(ctk.CTk):
    """Main IRIS Protocol application window."""
    
    def __init__(self):
        super().__init__()
        
        self.title("IRIS Protocol")
        self.minsize(1000, 720)
        self.configure(fg_color=Colors.BG_DARK)
        
        # State
        self.cipher = None
        self.operation_thread = None
        self.progress_queue = queue.Queue()
        self.detected_extension = ""
        self.cancellation_event = None
        
        # Start with splash (don't set geometry yet - will center after UI creation)
        self.withdraw()
        self._show_splash()
    
    def _show_splash(self):
        """Show splash screen during initialization."""
        self.splash = SplashScreen(self)
        self.splash.lift()
        self.splash.focus_force()
        
        # Loading sequence
        self.after(400, lambda: self.splash.set_status("Loading cipher engine..."))
        self.after(900, lambda: self.splash.set_status("Initializing stream generator..."))
        self.after(1400, lambda: self.splash.set_status("Preparing interface..."))
        self.after(1900, self._finish_loading)
    
    def _finish_loading(self):
        """Complete initialization and show main window."""
        self._create_ui()
        self._start_progress_monitor()
        
        self.splash.destroy()
        
        # Set initial size
        self.geometry("1150x820")
        self.update_idletasks()
        
        # Get screen and window dimensions
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = self.winfo_width()
        window_height = self.winfo_height()
        
        # Calculate perfect center position
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        # Set geometry with calculated position
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.update_idletasks()
        
        # Re-center if window size changed after update
        actual_width = self.winfo_width()
        actual_height = self.winfo_height()
        if actual_width != window_width or actual_height != window_height:
            x = (screen_width - actual_width) // 2
            y = (screen_height - actual_height) // 2
            self.geometry(f"+{x}+{y}")
            self.update_idletasks()
        
        # Now show the window
        self.deiconify()
        self.lift()
        self.focus_force()
    
    def _create_ui(self):
        """Build the main user interface."""
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=25, pady=20)
        
        self._create_header(main)
        
        # Content columns
        content = ctk.CTkFrame(main, fg_color="transparent")
        content.pack(fill="both", expand=True, pady=(20, 0))
        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)
        
        self._create_left_panel(content)
        self._create_right_panel(content)
    
    def _create_header(self, parent):
        """Create the header section."""
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x")
        
        # Logo
        logo_frame = ctk.CTkFrame(header, fg_color="transparent")
        logo_frame.pack(side="left")
        
        ctk.CTkLabel(
            logo_frame,
            text="IRIS",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=38, weight="bold"),
            text_color=Colors.IRIS_PRIMARY
        ).pack(side="left")
        
        ctk.CTkLabel(
            logo_frame,
            text="PROTOCOL",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=38, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left", padx=(8, 0))
        
        # Right side info
        info_frame = ctk.CTkFrame(header, fg_color="transparent")
        info_frame.pack(side="right")
        
        ctk.CTkLabel(
            info_frame,
            text="Image-based Randomized Information Security",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="e")
        
        ctk.CTkLabel(
            info_frame,
            text="SHA-256 Key Derivation • HMAC Stream Cipher",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="e")
    
    def _create_left_panel(self, parent):
        """Create the left control panel."""
        panel = ctk.CTkFrame(parent, fg_color=Colors.BG_PANEL, corner_radius=16)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        
        inner = ctk.CTkFrame(panel, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=24, pady=24)
        
        # Mode selector
        self.mode_selector = ModeSelector(inner, on_change=self._on_mode_change)
        self.mode_selector.pack(fill="x", pady=(0, 16))
        
        # File selectors
        files = ctk.CTkFrame(inner, fg_color="transparent")
        files.pack(fill="x", pady=(0, 16))
        
        self.key_selector = FileSelector(
            files,
            "Key Image",
            filetypes=[
                ("Image files", "*.png *.bmp *.tiff *.tif *.jpg *.jpeg *.webp"),
                ("All files", "*.*")
            ]
        )
        self.key_selector.pack(fill="x", pady=(0, 12))
        self.key_selector.browse_btn.configure(command=self._browse_key)
        
        self.input_selector = FileSelector(
            files,
            "Input File",
            on_change=self._on_input_change
        )
        self.input_selector.pack(fill="x", pady=(0, 12))
        
        self.output_selector = FileSelector(
            files,
            "Output File",
            mode="save"
        )
        self.output_selector.pack(fill="x")
        
        # Extension info
        self.ext_label = ctk.CTkLabel(
            files,
            text="",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
            text_color=Colors.IRIS_PRIMARY
        )
        self.ext_label.pack(anchor="w", pady=(6, 0))
        
        # Progress section
        self.progress = ProgressSection(inner)
        self.progress.pack(fill="x", pady=(8, 16))
        
        # Action buttons
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(fill="x", side="bottom")
        
        self.cancel_btn = ctk.CTkButton(
            self,
            text="CANCEL",
            command=self._cancel_operation,
            fg_color=Colors.RED,
            hover_color="#8B0000",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD, weight="bold"),
            state="disabled"
        )
        self.cancel_btn.pack(fill="x", pady=(0, 10))
        
        self.start_btn = ctk.CTkButton(
            btn_frame,
            text="START ENCRYPTION",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XL, weight="bold"),
            fg_color=Colors.GREEN,
            hover_color="#2bf57a",
            text_color=Colors.BG_DARK,
            height=54,
            corner_radius=12,
            command=self._start_operation
        )
        self.start_btn.pack(fill="x", pady=(0, 10))
        
        # Secondary buttons
        secondary = ctk.CTkFrame(btn_frame, fg_color="transparent")
        secondary.pack(fill="x")
        
        self.genkey_btn = ctk.CTkButton(
            secondary,
            text="Generate Key",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD, weight="bold"),
            fg_color=Colors.BG_CARD,
            hover_color=Colors.BG_HOVER,
            text_color=Colors.IRIS_PRIMARY,
            height=42,
            corner_radius=10,
            command=self._generate_key
        )
        self.genkey_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.clear_btn = ctk.CTkButton(
            secondary,
            text="Clear All",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD, weight="bold"),
            fg_color=Colors.BG_CARD,
            hover_color=Colors.BG_HOVER,
            text_color=Colors.TEXT_SECONDARY,
            height=42,
            corner_radius=10,
            command=self._clear_all
        )
        self.clear_btn.pack(side="left", fill="x", expand=True, padx=(5, 0))
    
    def _create_right_panel(self, parent):
        """Create the right info panel."""
        panel = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        panel.grid(row=0, column=1, sticky="nsew")
        
        # Key preview
        self.key_preview = KeyPreviewCard(panel)
        self.key_preview.pack(fill="x", pady=(0, 12))
        
        # Security info
        security = ctk.CTkFrame(panel, fg_color=Colors.BG_CARD, corner_radius=12)
        security.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(
            security,
            text="SECURITY",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(pady=(12, 6), padx=15, anchor="w")
        
        security_items = [
            ("SHA-256 Key Derivation", Colors.GREEN),
            ("128-bit Unique Nonce", Colors.GREEN),
            ("HMAC-SHA256 Stream", Colors.GREEN),
            ("Zero Pattern Leakage", Colors.GREEN),
        ]
        
        for text, color in security_items:
            row = ctk.CTkFrame(security, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=2)
            
            ctk.CTkLabel(
                row,
                text="●",
                font=ctk.CTkFont(size=10),
                text_color=color,
                width=20
            ).pack(side="left")
            
            ctk.CTkLabel(
                row,
                text=text,
                font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
                text_color=Colors.TEXT_SECONDARY
            ).pack(side="left")
        
        ctk.CTkFrame(security, fg_color="transparent", height=10).pack()
        
        # Statistics
        ctk.CTkLabel(
            panel,
            text="STATISTICS",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", pady=(8, 6))
        
        self.size_card = StatCard(panel, "File Size", "--", Colors.MAGENTA)
        self.size_card.pack(fill="x", pady=(0, 6))
        
        self.speed_card = StatCard(panel, "Speed", "--", Colors.CYAN)
        self.speed_card.pack(fill="x", pady=(0, 6))
        
        self.time_card = StatCard(panel, "Time", "--", Colors.YELLOW)
        self.time_card.pack(fill="x", pady=(0, 6))
        
        self.processed_card = StatCard(panel, "Processed", "--", Colors.GREEN)
        self.processed_card.pack(fill="x")
    
    def _on_mode_change(self, mode: str):
        """Handle mode change."""
        if mode == "encrypt":
            self.start_btn.configure(text="START ENCRYPTION", fg_color=Colors.GREEN)
            self.progress.set_color(Colors.IRIS_PRIMARY)
        else:
            self.start_btn.configure(text="START DECRYPTION", fg_color=Colors.CYAN)
            self.progress.set_color(Colors.CYAN)
        
        self._update_output_path()
    
    def _on_input_change(self, path: str):
        """Handle input file change."""
        self._update_output_path()
        
        # Try to detect extension for encrypted files
        mode = self.mode_selector.get_mode()
        if mode == "decrypt" and self.cipher and path:
            try:
                info = self.cipher.get_file_info(path)
                self.detected_extension = info['original_extension']
                self.ext_label.configure(text=f"Detected format: {self.detected_extension}")
            except Exception:
                self.ext_label.configure(text="")
                self.detected_extension = ""
    
    def _update_output_path(self):
        """Auto-generate output path."""
        input_path = self.input_selector.get_path()
        if not input_path:
            return
        
        input_path = Path(input_path)
        mode = self.mode_selector.get_mode()
        
        if mode == "encrypt":
            output = input_path.parent / f"{input_path.name}.enc"
            self.ext_label.configure(text=f"Original format ({input_path.suffix}) will be preserved")
        else:
            base = input_path.stem
            # Remove .enc extension if present
            if base.endswith('.enc'):
                base = base[:-4]  # Remove '.enc' (4 characters)
            
            ext = self.detected_extension or ""
            # Restore original filename
            output = input_path.parent / f"{base}{ext}"
        
        self.output_selector.set_path(str(output))
    
    def _browse_key(self):
        """Browse for key image."""
        from tkinter import filedialog
        
        path = filedialog.askopenfilename(
            filetypes=[
                ("Image files", "*.png *.bmp *.tiff *.tif *.jpg *.jpeg *.webp"),
                ("All files", "*.*")
            ]
        )
        
        if path:
            self.key_selector.set_path(path)
            self._load_key(path)
    
    def _load_key(self, path: str):
        """Load the key image."""
        try:
            self.cipher = IRISCipher(path)
            info = self.cipher.get_key_info()
            self.key_preview.set_image(path, info)
            self.progress.set_status(f"Key loaded: {info['dimensions']}")
        except Exception as e:
            self.cipher = None
            self.key_preview.clear()
            self.progress.set_status(f"Error: {e}")
            messagebox.showerror("Key Error", str(e))
    
    def _generate_key(self):
        """Open key generator dialog."""
        dialog = KeyGeneratorDialog(self)
        self.wait_window(dialog)
        
        if dialog.result:
            self.key_selector.set_path(dialog.result)
            self._load_key(dialog.result)
    
    def _clear_all(self):
        """Reset all inputs."""
        self.key_selector.clear()
        self.input_selector.clear()
        self.output_selector.clear()
        self.key_preview.clear()
        self.cipher = None
        self.detected_extension = ""
        self.ext_label.configure(text="")
        self.progress.reset()
        self.size_card.reset()
        self.speed_card.reset()
        self.time_card.reset()
        self.processed_card.reset()
    
    def _start_operation(self):
        """Start encrypt/decrypt operation."""
        if not self.cipher:
            messagebox.showerror("Error", "Please select a key image first.")
            return
        
        input_path = self.input_selector.get_path()
        if not input_path or not os.path.exists(input_path):
            messagebox.showerror("Error", "Please select a valid input file.")
            return
        
        output_path = self.output_selector.get_path()
        if not output_path:
            messagebox.showerror("Error", "Please specify an output file.")
            return
        
        file_size = os.path.getsize(input_path)
        mode = self.mode_selector.get_mode()
        
        # Reset stats
        self.progress.reset()
        self.size_card.set_value(format_size(file_size))
        self.processed_card.set_value("0 B")
        self.speed_card.set_value("--")
        self.time_card.set_value("--")
        
        self._set_controls_enabled(False)
        self.progress.set_status(f"{'Encrypting' if mode == 'encrypt' else 'Decrypting'}...")
        
        # Create cancellation event
        self.cancellation_event = threading.Event()
        if self.cipher:
            self.cipher.set_cancellation_event(self.cancellation_event)
        
        # Start worker thread
        self.operation_thread = threading.Thread(
            target=self._run_operation,
            args=(mode, input_path, output_path, file_size),
            daemon=True
        )
        self.operation_thread.start()
    
    def _run_operation(self, mode: str, input_path: str, output_path: str, file_size: int):
        """Worker thread for encryption/decryption."""
        try:
            start = time.time()
            last_update = 0
            update_interval = 0.1  # Update UI every 100ms (10 times per second)
            
            def callback(done, total):
                nonlocal last_update
                current_time = time.time()
                
                # Throttle updates to prevent UI lag
                if current_time - last_update < update_interval:
                    return
                
                last_update = current_time
                elapsed = current_time - start
                speed = done / elapsed if elapsed > 0 else 0
                progress = done / total if total > 0 else 0
                
                # Use put_nowait to avoid blocking, drop if queue is full
                try:
                    self.progress_queue.put_nowait({
                        'type': 'progress',
                        'done': done,
                        'total': total,
                        'progress': min(progress, 1.0),
                        'speed': speed,
                        'elapsed': elapsed
                    })
                except queue.Full:
                    pass  # Skip this update if queue is full
            
            if mode == "encrypt":
                _, final_path = self.cipher.encrypt_file(
                    input_path, output_path, callback, overwrite=False
                )
            else:
                _, final_path = self.cipher.decrypt_file(
                    input_path, output_path, callback, overwrite=False
                )
            
            self.progress_queue.put({
                'type': 'complete',
                'mode': mode,
                'elapsed': time.time() - start,
                'output': final_path
            })
            
        except Exception as e:
            self.progress_queue.put({
                'type': 'error',
                'message': str(e)
            })
    
    def _start_progress_monitor(self):
        """Start monitoring progress queue."""
        self._check_progress()
    
    def _check_progress(self):
        """Process progress queue updates."""
        # Process multiple messages but limit to prevent UI lag
        processed = 0
        max_per_check = 10  # Process max 10 messages per check cycle
        
        try:
            while processed < max_per_check:
                msg = self.progress_queue.get_nowait()
                processed += 1
                
                if msg['type'] == 'progress':
                    # Only update UI with the latest progress message
                    self.progress.set_progress(msg['progress'])
                    self.processed_card.set_value(format_size(msg['done']))
                    self.speed_card.set_value(f"{format_size(msg['speed'])}/s")
                    self.time_card.set_value(format_time(msg['elapsed']))
                
                elif msg['type'] == 'complete':
                    self.progress.set_progress(1.0)
                    self.progress.set_status(
                        f"{'Encryption' if msg['mode'] == 'encrypt' else 'Decryption'} "
                        f"complete ({format_time(msg['elapsed'])})"
                    )
                    self._set_controls_enabled(True)
                    
                    if msg.get('output'):
                        self.output_selector.set_path(msg['output'])
                    
                    messagebox.showinfo(
                        "Success",
                        f"{'Encryption' if msg['mode'] == 'encrypt' else 'Decryption'} "
                        f"completed!\n\nOutput: {msg.get('output', '')}\n"
                        f"Time: {format_time(msg['elapsed'])}"
                    )
                    # Stop processing after completion
                    break
                
                elif msg['type'] == 'error':
                    self.progress.set_status(f"Error: {msg['message']}")
                    self._set_controls_enabled(True)
                    
                    # Show appropriate error message based on error type
                    error_msg = msg['message']
                    if 'HMAC' in error_msg or 'tampered' in error_msg.lower():
                        title = "Security Error - Integrity Check Failed"
                        detail = (
                            "The encrypted file failed integrity verification.\n\n"
                            "Possible causes:\n"
                            "• File was corrupted during transfer\n"
                            "• File was modified or tampered with\n"
                            "• Wrong key image used\n"
                            "• File is not a valid IRIS encrypted file\n\n"
                            "For security, decryption was aborted."
                        )
                        messagebox.showerror(title, f"{error_msg}\n\n{detail}")
                    elif 'Invalid' in error_msg or 'corrupted' in error_msg.lower():
                        title = "Invalid File"
                        messagebox.showerror(title, error_msg)
                    elif 'FileExistsError' in error_msg or 'exists' in error_msg.lower():
                        title = "File Already Exists"
                        messagebox.showerror(title, 
                            f"{error_msg}\n\nThe file was automatically renamed to prevent overwrite.")
                    else:
                        messagebox.showerror("Error", error_msg)
                    
                    # Stop processing after error
                    break
                    
        except queue.Empty:
            pass
        
        # Continue checking (unless we hit complete/error)
        self.after(50, self._check_progress)
    
    def _set_controls_enabled(self, enabled: bool):
        """Enable/disable controls."""
        state = "normal" if enabled else "disabled"
        self.start_btn.configure(state=state)
        self.genkey_btn.configure(state=state)
        self.clear_btn.configure(state=state)
        # Cancel button is enabled when operation is running
        self.cancel_btn.configure(state="normal" if not enabled else "disabled")
    
    def _cancel_operation(self):
        """Cancel the current encryption/decryption operation."""
        if self.cancellation_event:
            self.cancellation_event.set()
            self.progress.set_status("Cancelling...")
            self.cancel_btn.configure(state="disabled")