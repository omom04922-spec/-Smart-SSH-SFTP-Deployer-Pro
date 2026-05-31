import customtkinter as ctk

# --- SUPABASE THEME COLORS (TUPLES FOR LIGHT / DARK MODE COMPATIBILITY) ---
BG_COLOR = ("#F8FAFC", "#121212")              # Main window background (Slate-50 in Light mode)
SIDEBAR_BG = ("#F1F5F9", "#171717")            # Sidebar background (Slate-100 in Light mode)
CARD_BG = ("#FFFFFF", "#1C1C1C")               # Cards/Frames background
BORDER_COLOR = ("#E2E8F0", "#2E2E2E")          # Border divider color (Slate-200 in Light mode)
ACCENT_GREEN = ("#10B981", "#3ECF8E")          # Supabase green accent
ACCENT_GREEN_HOVER = ("#059669", "#24B47E")    # Green button hover
TEXT_BRIGHT = ("#0F172A", "#FAFAFA")           # High-contrast text (Slate-900 in Light mode)
TEXT_MUTED = ("#475569", "#A1A1AA")            # Muted/Secondary text (Slate-600 in Light mode)
ERROR_RED = ("#EF4444", "#FA2E59")             # Error badge crimson red
ERROR_RED_HOVER = ("#DC2626", "#DC2626")       # Error hover
BTN_SECONDARY = ("#F1F5F9", "#2E2E2E")         # Neutral button background (Slate-100 in Light mode)
BTN_SECONDARY_HOVER = ("#E2E8F0", "#3E3E3E")   # Neutral button hover (Slate-200 in Light mode)

def get_theme_color(color_tuple):
    """Helper to resolve a color tuple into a single string for native Tkinter commands."""
    if isinstance(color_tuple, tuple) and len(color_tuple) == 2:
        return color_tuple[0] if ctk.get_appearance_mode() == "Light" else color_tuple[1]
    return color_tuple
