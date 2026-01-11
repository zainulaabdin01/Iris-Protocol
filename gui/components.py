"""
IRIS Protocol - GUI Components

Reusable UI components for the application.
"""

import customtkinter as ctk
from tkinter import filedialog
from typing import Optional, Callable, Dict
from PIL import Image

from .theme import Colors, Fonts


class StatCard(ctk.CTkFrame):
    """Card widget displaying a statistic with label and value."""
    
    def __init__(
        self, 
        parent, 
        title: str, 
        value: str = "--",
        color: str = Colors.CYAN, 
        **kwargs
    ):
        super().__init__(parent, fg_color=Colors.BG_CARD, corner_radius=12, **kwargs)
        
        self.title_label = ctk.CTkLabel(
            self,
            text=title.upper(),
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        )
        self.title_label.pack(pady=(12, 2), padx=15, anchor="w")
        
        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(family=Fonts.FAMILY_MONO, size=17, weight="bold"),
            text_color=color
        )
        self.value_label.pack(pady=(0, 12), padx=15, anchor="w")
    
    def set_value(self, value: str, color: str = None):
        """Update the displayed value."""
        self.value_label.configure(text=value)
        if color:
            self.value_label.configure(text_color=color)
    
    def reset(self):
        """Reset to default state."""
        self.value_label.configure(text="--")


class FileSelector(ctk.CTkFrame):
    """File selection widget with label, entry, and browse button."""
    
    def __init__(
        self,
        parent,
        label: str,
        mode: str = "open",
        filetypes: list = None,
        on_change: Callable[[str], None] = None,
        **kwargs
    ):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.mode = mode
        self.filetypes = filetypes or [("All files", "*.*")]
        self.on_change = on_change
        
        # Label
        self._label = ctk.CTkLabel(
            self,
            text=label.upper(),
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        )
        self._label.pack(anchor="w", pady=(0, 4))
        
        # Input frame
        input_frame = ctk.CTkFrame(self, fg_color=Colors.BG_INPUT, corner_radius=10)
        input_frame.pack(fill="x")
        
        # Path entry
        self.entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Select a file...",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD),
            fg_color="transparent",
            border_width=0,
            height=42
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(12, 0))
        
        # Browse button
        self.browse_btn = ctk.CTkButton(
            input_frame,
            text="Browse",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM, weight="bold"),
            fg_color=Colors.IRIS_PRIMARY,
            hover_color=Colors.IRIS_SECONDARY,
            width=85,
            height=34,
            corner_radius=8,
            command=self._browse
        )
        self.browse_btn.pack(side="right", padx=4, pady=4)
    
    def _browse(self):
        """Open file browser dialog."""
        if self.mode == "open":
            path = filedialog.askopenfilename(filetypes=self.filetypes)
        else:
            path = filedialog.asksaveasfilename(filetypes=self.filetypes)
        
        if path:
            self.set_path(path)
            if self.on_change:
                self.on_change(path)
    
    def set_path(self, path: str):
        """Set the path in the entry."""
        self.entry.delete(0, "end")
        self.entry.insert(0, path)
    
    def get_path(self) -> Optional[str]:
        """Get the current path."""
        return self.entry.get() or None
    
    def clear(self):
        """Clear the entry."""
        self.entry.delete(0, "end")


class KeyPreviewCard(ctk.CTkFrame):
    """Card showing key image preview and information."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=Colors.BG_CARD, corner_radius=12, **kwargs)
        
        # Title
        ctk.CTkLabel(
            self,
            text="KEY IMAGE",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(pady=(12, 8), padx=15, anchor="w")
        
        # Preview frame
        self.preview_frame = ctk.CTkFrame(
            self,
            fg_color=Colors.BG_INPUT,
            corner_radius=8,
            height=90,
            width=90
        )
        self.preview_frame.pack(pady=5, padx=15)
        self.preview_frame.pack_propagate(False)
        
        # Placeholder
        self.placeholder = ctk.CTkLabel(
            self.preview_frame,
            text="No Key",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_MUTED
        )
        self.placeholder.place(relx=0.5, rely=0.5, anchor="center")
        
        # Image label
        self.image_label = ctk.CTkLabel(self.preview_frame, text="")
        
        # Info frame
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.pack(pady=(8, 12), padx=15, fill="x")
        
        self.protocol_label = ctk.CTkLabel(
            self.info_frame,
            text="Protocol: IRIS",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
            text_color=Colors.IRIS_PRIMARY
        )
        self.protocol_label.pack(anchor="w")
        
        self.dim_label = ctk.CTkLabel(
            self.info_frame,
            text="Dimensions: --",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_SECONDARY
        )
        self.dim_label.pack(anchor="w")
        
        self.hash_label = ctk.CTkLabel(
            self.info_frame,
            text="Key: --",
            font=ctk.CTkFont(family=Fonts.FAMILY_MONO, size=Fonts.SIZE_XS),
            text_color=Colors.TEXT_MUTED
        )
        self.hash_label.pack(anchor="w")
        
        self._photo = None
    
    def set_image(self, image_path: str, info: Dict):
        """Set the key image and display info."""
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            img.thumbnail((80, 80), Image.Resampling.LANCZOS)
            
            self._photo = ctk.CTkImage(
                light_image=img,
                dark_image=img,
                size=(img.width, img.height)
            )
            
            self.placeholder.place_forget()
            self.image_label.configure(image=self._photo)
            self.image_label.place(relx=0.5, rely=0.5, anchor="center")
            
            self.dim_label.configure(text=f"Dimensions: {info['dimensions']}")
            self.hash_label.configure(text=f"Key: {info['key_hash']}...")
            
        except Exception:
            self.clear()
    
    def clear(self):
        """Clear the preview."""
        self.image_label.place_forget()
        self.placeholder.place(relx=0.5, rely=0.5, anchor="center")
        self.dim_label.configure(text="Dimensions: --")
        self.hash_label.configure(text="Key: --")


class ProgressSection(ctk.CTkFrame):
    """Progress bar with percentage and status label."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 6))
        
        ctk.CTkLabel(
            header,
            text="PROGRESS",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(side="left")
        
        self.percent_label = ctk.CTkLabel(
            header,
            text="0%",
            font=ctk.CTkFont(family=Fonts.FAMILY_MONO, size=Fonts.SIZE_LG, weight="bold"),
            text_color=Colors.CYAN
        )
        self.percent_label.pack(side="right")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            self,
            height=10,
            fg_color=Colors.BG_INPUT,
            progress_color=Colors.IRIS_PRIMARY,
            corner_radius=5
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)
        
        # Status label
        self.status_label = ctk.CTkLabel(
            self,
            text="Ready",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD),
            text_color=Colors.TEXT_SECONDARY
        )
        self.status_label.pack(anchor="w", pady=(8, 0))
    
    def set_progress(self, value: float):
        """Set progress (0.0 to 1.0)."""
        self.progress_bar.set(value)
        self.percent_label.configure(text=f"{value * 100:.1f}%")
    
    def set_status(self, text: str):
        """Set status text."""
        self.status_label.configure(text=text)
    
    def set_color(self, color: str):
        """Set progress bar color."""
        self.progress_bar.configure(progress_color=color)
        self.percent_label.configure(text_color=color)
    
    def reset(self):
        """Reset to default state."""
        self.progress_bar.set(0)
        self.percent_label.configure(text="0%")
        self.status_label.configure(text="Ready")
        self.progress_bar.configure(progress_color=Colors.IRIS_PRIMARY)


class ModeSelector(ctk.CTkFrame):
    """Toggle button selector for encrypt/decrypt mode."""
    
    def __init__(
        self,
        parent,
        on_change: Callable[[str], None] = None,
        **kwargs
    ):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.mode = "encrypt"
        self.on_change = on_change
        
        # Label
        ctk.CTkLabel(
            self,
            text="OPERATION",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", pady=(0, 6))
        
        # Button frame
        btn_frame = ctk.CTkFrame(self, fg_color=Colors.BG_INPUT, corner_radius=10)
        btn_frame.pack(fill="x")
        
        self.encrypt_btn = ctk.CTkButton(
            btn_frame,
            text="ENCRYPT",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG, weight="bold"),
            fg_color=Colors.IRIS_PRIMARY,
            hover_color=Colors.IRIS_SECONDARY,
            height=44,
            corner_radius=8,
            command=lambda: self._set_mode("encrypt")
        )
        self.encrypt_btn.pack(side="left", fill="x", expand=True, padx=4, pady=4)
        
        self.decrypt_btn = ctk.CTkButton(
            btn_frame,
            text="DECRYPT",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG, weight="bold"),
            fg_color="transparent",
            hover_color=Colors.BG_HOVER,
            text_color=Colors.TEXT_SECONDARY,
            height=44,
            corner_radius=8,
            command=lambda: self._set_mode("decrypt")
        )
        self.decrypt_btn.pack(side="left", fill="x", expand=True, padx=4, pady=4)
    
    def _set_mode(self, mode: str):
        """Set the current mode."""
        self.mode = mode
        
        if mode == "encrypt":
            self.encrypt_btn.configure(
                fg_color=Colors.IRIS_PRIMARY,
                text_color=Colors.TEXT_PRIMARY
            )
            self.decrypt_btn.configure(
                fg_color="transparent",
                text_color=Colors.TEXT_SECONDARY
            )
        else:
            self.decrypt_btn.configure(
                fg_color=Colors.IRIS_PRIMARY,
                text_color=Colors.TEXT_PRIMARY
            )
            self.encrypt_btn.configure(
                fg_color="transparent",
                text_color=Colors.TEXT_SECONDARY
            )
        
        if self.on_change:
            self.on_change(mode)
    
    def get_mode(self) -> str:
        """Get current mode."""
        return self.mode
