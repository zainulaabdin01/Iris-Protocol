"""
IRIS Protocol - GUI Theme

Color palette and font configuration for the application.
"""


class Colors:
    """Application color palette - Dark cyberpunk aesthetic."""
    
    # Backgrounds
    BG_DARK = "#0a0b10"
    BG_PANEL = "#11121a"
    BG_CARD = "#181924"
    BG_INPUT = "#1f2130"
    BG_HOVER = "#282a3a"
    
    # Brand colors
    IRIS_PRIMARY = "#6366f1"    # Indigo
    IRIS_SECONDARY = "#8b5cf6"  # Violet
    IRIS_ACCENT = "#a78bfa"     # Light violet
    
    # Semantic colors
    RED = "#ef4444"
    GREEN = "#22c55e"
    BLUE = "#3b82f6"
    CYAN = "#06b6d4"
    YELLOW = "#eab308"
    ORANGE = "#f97316"
    MAGENTA = "#d946ef"
    
    # Text
    TEXT_PRIMARY = "#f8fafc"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"
    TEXT_DISABLED = "#475569"
    
    # Borders
    BORDER = "#2d3148"
    BORDER_FOCUS = "#6366f1"
    
    # Status
    SUCCESS = "#22c55e"
    WARNING = "#f59e0b"
    ERROR = "#ef4444"
    INFO = "#06b6d4"


class Fonts:
    """Application font configuration."""
    
    # Font families
    FAMILY = "Segoe UI"
    FAMILY_MONO = "Cascadia Code"
    
    # Font sizes
    SIZE_XS = 10
    SIZE_SM = 11
    SIZE_MD = 12
    SIZE_LG = 14
    SIZE_XL = 16
    SIZE_2XL = 20
    SIZE_3XL = 28
    SIZE_4XL = 36
    
    @classmethod
    def heading(cls):
        """Large heading font."""
        return (cls.FAMILY, cls.SIZE_3XL, "bold")
    
    @classmethod
    def subheading(cls):
        """Subheading font."""
        return (cls.FAMILY, cls.SIZE_LG, "bold")
    
    @classmethod
    def body(cls):
        """Body text font."""
        return (cls.FAMILY, cls.SIZE_MD)
    
    @classmethod
    def small(cls):
        """Small text font."""
        return (cls.FAMILY, cls.SIZE_SM)
    
    @classmethod
    def label(cls):
        """Label font."""
        return (cls.FAMILY, cls.SIZE_XS, "bold")
    
    @classmethod
    def mono(cls):
        """Monospace font."""
        return (cls.FAMILY_MONO, cls.SIZE_MD)
    
    @classmethod
    def mono_small(cls):
        """Small monospace font."""
        return (cls.FAMILY_MONO, cls.SIZE_SM)
