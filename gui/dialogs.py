"""
IRIS Protocol - GUI Dialogs

Dialog windows for the application.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox

from .theme import Colors, Fonts
from iris_protocol import generate_key_image, format_size


class SplashScreen(ctk.CTkToplevel):
    """Application splash/loading screen."""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("")
        self.configure(fg_color=Colors.BG_DARK)
        self.overrideredirect(True)
        
        # Create UI first
        self._create_ui()
        self._start_animation()
        
        # Use fixed size for splash screen (more reliable)
        window_width = 520
        window_height = 400
        
        # Get screen dimensions
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calculate perfect center position
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        # Set geometry with calculated position
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Force update to ensure positioning is applied
        self.update_idletasks()
        
        # Re-center after update (in case window size changed slightly)
        actual_width = self.winfo_width()
        actual_height = self.winfo_height()
        if actual_width != window_width or actual_height != window_height:
            x = (screen_width - actual_width) // 2
            y = (screen_height - actual_height) // 2
            self.geometry(f"+{x}+{y}")
            self.update_idletasks()
    
    def _create_ui(self):
        """Create splash screen UI."""
        container = ctk.CTkFrame(self, fg_color=Colors.BG_PANEL, corner_radius=20)
        container.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Logo
        logo_frame = ctk.CTkFrame(container, fg_color="transparent")
        logo_frame.pack(pady=(50, 15))
        
        ctk.CTkLabel(
            logo_frame,
            text="IRIS",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=56, weight="bold"),
            text_color=Colors.IRIS_PRIMARY
        ).pack()
        
        ctk.CTkLabel(
            logo_frame,
            text="PROTOCOL",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=24, weight="bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack()
        
        # Tagline
        ctk.CTkLabel(
            container,
            text="Image-based Randomized Information Security",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG),
            text_color=Colors.TEXT_MUTED
        ).pack(pady=(20, 40))
        
        # Loading indicator
        self.loading_frame = ctk.CTkFrame(container, fg_color="transparent")
        self.loading_frame.pack()
        
        self.dots = []
        for i in range(5):
            dot = ctk.CTkLabel(
                self.loading_frame,
                text="●",
                font=ctk.CTkFont(size=18),
                text_color=Colors.TEXT_MUTED
            )
            dot.pack(side="left", padx=5)
            self.dots.append(dot)
        
        # Status
        self.status_label = ctk.CTkLabel(
            container,
            text="Initializing...",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_SM),
            text_color=Colors.TEXT_MUTED
        )
        self.status_label.pack(pady=(20, 0))
    
    def _start_animation(self):
        """Start loading animation."""
        self.animation_frame = 0
        self._animate()
    
    def _animate(self):
        """Animate loading dots."""
        if not self.winfo_exists():
            return
        
        colors = [
            Colors.IRIS_PRIMARY,
            Colors.IRIS_SECONDARY, 
            Colors.IRIS_ACCENT,
            Colors.CYAN,
            Colors.MAGENTA
        ]
        
        for i, dot in enumerate(self.dots):
            offset = (self.animation_frame + i * 2) % 10
            if offset < 5:
                dot.configure(text_color=colors[i])
            else:
                dot.configure(text_color=Colors.TEXT_MUTED)
        
        self.animation_frame = (self.animation_frame + 1) % 10
        self.after(100, self._animate)
    
    def set_status(self, text: str):
        """Update status text."""
        if self.winfo_exists():
            self.status_label.configure(text=text)


class KeyGeneratorDialog(ctk.CTkToplevel):
    """Dialog for generating a new key image."""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.title("Generate Key Image")
        self.geometry("440x420")
        self.configure(fg_color=Colors.BG_PANEL)
        self.resizable(False, False)
        
        self.result = None
        
        self.transient(parent)
        self.grab_set()
        
        self._create_ui()
        
        # Center on parent
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_ui(self):
        """Create dialog UI."""
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Title
        ctk.CTkLabel(
            inner,
            text="Generate Key Image",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_2XL, weight="bold"),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 4))
        
        ctk.CTkLabel(
            inner,
            text="Create a cryptographically random key image",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 24))
        
        # Width input
        ctk.CTkLabel(
            inner,
            text="WIDTH (PIXELS)",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", pady=(0, 6))
        
        self.width_entry = ctk.CTkEntry(
            inner,
            placeholder_text="256",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG),
            fg_color=Colors.BG_INPUT,
            border_width=0,
            height=44,
            corner_radius=10
        )
        self.width_entry.pack(fill="x", pady=(0, 16))
        self.width_entry.insert(0, "256")
        
        # Height input
        ctk.CTkLabel(
            inner,
            text="HEIGHT (PIXELS)",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_XS, weight="bold"),
            text_color=Colors.TEXT_MUTED
        ).pack(anchor="w", pady=(0, 6))
        
        self.height_entry = ctk.CTkEntry(
            inner,
            placeholder_text="256",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG),
            fg_color=Colors.BG_INPUT,
            border_width=0,
            height=44,
            corner_radius=10
        )
        self.height_entry.pack(fill="x", pady=(0, 16))
        self.height_entry.insert(0, "256")
        
        # Info label
        self.info_label = ctk.CTkLabel(
            inner,
            text="Entropy: 65,536 pixels = 192 KB key material",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_MD),
            text_color=Colors.IRIS_PRIMARY
        )
        self.info_label.pack(anchor="w", pady=(0, 24))
        
        # Bind updates
        self.width_entry.bind("<KeyRelease>", self._update_info)
        self.height_entry.bind("<KeyRelease>", self._update_info)
        
        # Buttons
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(fill="x", side="bottom")
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG, weight="bold"),
            fg_color=Colors.BG_CARD,
            hover_color=Colors.BG_HOVER,
            text_color=Colors.TEXT_SECONDARY,
            height=46,
            corner_radius=10,
            command=self.destroy
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        
        ctk.CTkButton(
            btn_frame,
            text="Generate",
            font=ctk.CTkFont(family=Fonts.FAMILY, size=Fonts.SIZE_LG, weight="bold"),
            fg_color=Colors.IRIS_PRIMARY,
            hover_color=Colors.IRIS_SECONDARY,
            height=46,
            corner_radius=10,
            command=self._generate
        ).pack(side="left", fill="x", expand=True, padx=(6, 0))
    
    def _update_info(self, event=None):
        """Update entropy info label."""
        try:
            width = int(self.width_entry.get() or 0)
            height = int(self.height_entry.get() or 0)
            total = width * height
            size_bytes = total * 3
            self.info_label.configure(
                text=f"Entropy: {total:,} pixels = {format_size(size_bytes)} key material"
            )
        except ValueError:
            self.info_label.configure(text="Invalid dimensions")
    
    def _generate(self):
        """Generate the key image."""
        try:
            width = int(self.width_entry.get())
            height = int(self.height_entry.get())
            
            if width <= 0 or height <= 0:
                raise ValueError("Dimensions must be positive")
            
            path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png")],
                initialfile=f"iris_key_{width}x{height}.png"
            )
            
            if path:
                generate_key_image(path, width, height)
                self.result = path
                self.destroy()
                
        except ValueError as e:
            messagebox.showerror("Error", str(e))
