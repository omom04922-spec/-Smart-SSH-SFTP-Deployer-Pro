import os
import sys
import threading
import tkinter as tk
import customtkinter as ctk

# Configure standard encodings if streams are present (prevents crash under PyInstaller --noconsole)
if sys.stdout is not None:
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr is not None:
    sys.stderr.reconfigure(encoding='utf-8')

# Import styles and themes
from styles import (
    BG_COLOR, SIDEBAR_BG, CARD_BG, BORDER_COLOR, ACCENT_GREEN, ACCENT_GREEN_HOVER, 
    TEXT_BRIGHT, TEXT_MUTED, ERROR_RED, ERROR_RED_HOVER, BTN_SECONDARY, BTN_SECONDARY_HOVER,
    get_theme_color
)

# Import config, translations, helpers, components, and workers
from config import load_config, save_config_data
from translations import TRANSLATIONS
from helpers import format_size
from ui_components import CustomDialog, CustomConfirmDialog, OverlayLoadingFrame
from ui_panels import ConnectionPanel, ExclusionsPanel, CommandsPanel, ConsolePanel, SettingsPanel
from deploy_worker import run_deployment_thread_action

# --- MAIN APP CLASS (WITH TRANSITIONS & DIALOG DISPATCHERS) ---

class DeploymentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Load configuration
        self.config = load_config()
        
        # Setup Window
        self.title("Smart SSH/SFTP Deployer Pro")
        self.geometry("980x720")
        self.minsize(900, 650)
        self.center_window(980, 720)
        
        # Set Window Icon with a short delay to ensure the window handle is fully registered by Windows
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            icon_dir = sys._MEIPASS
        elif getattr(sys, 'frozen', False):
            icon_dir = os.path.dirname(sys.executable)
        else:
            icon_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(icon_dir, "app_icon.ico")
        if not os.path.exists(icon_path) and getattr(sys, 'frozen', False):
            icon_path = os.path.join(os.path.dirname(sys.executable), "app_icon.ico")
        if os.path.exists(icon_path):
            self.after(200, lambda: self._set_icon_safe(icon_path))
        
        # Set theme (Supabase branding & persistent theme config)
        current_theme = self.config.get("theme", "Dark")
        ctk.set_appearance_mode(current_theme)
        self.configure(fg_color=BG_COLOR)
        
        # Fonts
        self.title_font = ctk.CTkFont(family="Segoe UI", size=20, weight="bold")
        self.header_font = ctk.CTkFont(family="Segoe UI", size=15, weight="bold")
        self.body_font = ctk.CTkFont(family="Segoe UI", size=13)
        self.small_font = ctk.CTkFont(family="Segoe UI", size=11, weight="bold")
        self.mono_font = ctk.CTkFont(family="Consolas", size=11)
        
        # Deployment Thread & State variables
        self.deploy_thread = None
        self.cancel_requested = False
        self.is_deploying = False
        
        # Create Main Layout structure
        self.grid_columnconfigure(0, weight=0, minsize=240)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Initialize UI sidebar
        self.create_sidebar()
        
        # Initialize container & modular panel instances
        self.container = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        self.container.grid(row=0, column=1, sticky="nsew")
        
        self.panels = {
            "connection": ConnectionPanel(self.container, self),
            "exclusions": ExclusionsPanel(self.container, self),
            "commands": CommandsPanel(self.container, self),
            "console": ConsolePanel(self.container, self),
            "settings": SettingsPanel(self.container, self)
        }
        
        # Loading Overlay Screen
        self.loading_overlay = OverlayLoadingFrame(self.container, self)
        
        # Show default connection panel
        self.active_tab = None
        self.select_tab("connection")
        
        # Translate app elements
        self.update_ui_texts()
        
        # Bind Close protocols
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Optimize rendering on Windows by updating the window class background brush matching active theme color
        self.after(100, self.update_class_background)

    def center_window(self, width, height):
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _set_icon_safe(self, path):
        try:
            self.iconbitmap(path)
        except Exception:
            pass

    def update_class_background(self):
        """Sets the Win32 window class background brush of the client area (class TkChild) 
        to the active theme's background color. This prevents white/gray/black flashes and 
        empty space artifacts during page navigation/resizing on Windows, without interfering 
        with the window title bar buttons (Minimize, Maximize, Close).
        """
        if sys.platform.startswith("win"):
            try:
                import ctypes
                hwnd = self.winfo_id()
                # Target the client area window (class TkChild) instead of the parent wrapper (class TkTopLevel)
                # to preserve default non-client mouse routing and title bar button rendering.
                target_hwnd = hwnd
                
                # Retrieve the active theme's background color in hex
                bg_hex = get_theme_color(BG_COLOR)
                if bg_hex.startswith("#"):
                    bg_hex = bg_hex[1:]
                
                # Convert RGB/hex to BGR COLORREF format for Win32 CreateSolidBrush
                r = int(bg_hex[0:2], 16)
                g = int(bg_hex[2:4], 16)
                b = int(bg_hex[4:6], 16)
                colorref = r | (g << 8) | (b << 16)
                
                # Create a solid brush matching the theme color
                hbrush = ctypes.windll.gdi32.CreateSolidBrush(colorref)
                if hbrush:
                    # GCLP_HBRBACKGROUND = -10 (Class background brush index)
                    if ctypes.sizeof(ctypes.c_void_p) == 8:
                        # 64-bit Windows
                        old_brush = ctypes.windll.user32.SetClassLongPtrW(target_hwnd, -10, hbrush)
                    else:
                        # 32-bit Windows
                        old_brush = ctypes.windll.user32.SetClassLongW(target_hwnd, -10, hbrush)
                    
                    # Force window invalidation to repaint immediately
                    ctypes.windll.user32.InvalidateRect(target_hwnd, None, True)
            except Exception as e:
                pass

    def create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, fg_color=SIDEBAR_BG, corner_radius=0, width=240)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1) # Spacer
        
        # Sidebar App Logo (Lightning bolt styled emerald green)
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame, 
            text="⚡ SMART DEPLOY", 
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=ACCENT_GREEN
        )
        self.logo_label.pack(pady=(35, 35), padx=20, anchor="w")
        
        self.sidebar_buttons = {}
        tabs = [
            ("connection", "🔌 Connection & Paths"),
            ("exclusions", "🚫 File Exclusions"),
            ("commands", "📜 Post-Deploy Commands"),
            ("console", "🚀 Deploy Console"),
            ("settings", "⚙️ Settings")
        ]
        
        for name, label in tabs:
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=label,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                height=46,
                corner_radius=8,
                border_spacing=12,
                anchor="w",
                fg_color="transparent",
                text_color=TEXT_MUTED,
                hover_color=BTN_SECONDARY,
                command=lambda n=name: self.select_tab(n)
            )
            btn.pack(fill="x", padx=15, pady=5)
            self.sidebar_buttons[name] = btn
            
        # Version
        self.version_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="v2.2.0 (Bilingual Edition)",
            font=self.small_font,
            text_color="#434343"
        )
        self.version_label.pack(side="bottom", pady=20)

    def select_tab(self, tab_name):
        if self.is_deploying and tab_name != "console":
            self.show_dialog(self.get_txt("title"), self.get_txt("confirm_exit"), "warning")
            return
            
        if self.active_tab == tab_name:
            return
            
        # Auto-save settings from fields before navigating away
        if self.active_tab == "connection":
            self.panels["connection"].save_to_config()
            
        self.active_tab = tab_name
        
        # Update sidebar active backgrounds (Supabase menu indicators)
        for name, btn in self.sidebar_buttons.items():
            if name == tab_name:
                btn.configure(fg_color=BTN_SECONDARY, text_color=ACCENT_GREEN)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_MUTED)
                
        # Hide all panel views
        for frame in self.panels.values():
            frame.pack_forget()
            frame.place_forget()
            
        # Display selected frame using slide-up transition animation
        new_frame = self.panels[tab_name]
        self.animate_slide_up(new_frame)

    def animate_slide_up(self, frame):
        """Triggers a smooth slide-up navigation transition effect using relative place constraints to avoid double-redraws and CTk limitations."""
        frame.pack_forget()
        frame.place_forget()
        
        steps = 8
        delay = 12  # Milliseconds
        start_rely = 0.08
        target_rely = 0.03
        
        def animate_step(i):
            if i >= steps:
                # Lock it permanently at the target padding position using relative place
                frame.place(relx=0.025, rely=target_rely, relwidth=0.95, relheight=0.94)
                return
            current_rely = start_rely - (i * (start_rely - target_rely) / steps)
            frame.place(relx=0.025, rely=current_rely, relwidth=0.95, relheight=0.94)
            self.after(delay, lambda: animate_step(i + 1))
            
        animate_step(0)

    # --- LOCALIZATION TRANSLATOR ---
    
    def get_txt(self, key):
        lang = self.config.get("language", "ar")
        return TRANSLATIONS.get(lang, TRANSLATIONS["ar"]).get(key, key)

    def update_ui_texts(self):
        # Update sidebar logo and menu names
        self.logo_label.configure(text=self.get_txt("sidebar_logo"))
        self.sidebar_buttons["connection"].configure(text=self.get_txt("tab_connection"))
        self.sidebar_buttons["exclusions"].configure(text=self.get_txt("tab_exclusions"))
        self.sidebar_buttons["commands"].configure(text=self.get_txt("tab_commands"))
        self.sidebar_buttons["console"].configure(text=self.get_txt("tab_console"))
        self.sidebar_buttons["settings"].configure(text=self.get_txt("tab_settings"))
        
        # Trigger dynamic localizations updates on child frames
        for panel in self.panels.values():
            if hasattr(panel, "update_ui_texts"):
                panel.update_ui_texts()

    # --- CUSTOM DIALOG WRAPPERS ---
    
    def show_dialog(self, title, message, dialog_type="info", callback=None):
        CustomDialog(self, title, message, dialog_type, callback)

    def show_confirm(self, title, message, callback):
        CustomConfirmDialog(self, title, message, callback)

    def show_loading_overlay(self, message_key):
        self.loading_overlay.start(self.get_txt(message_key))

    def hide_loading_overlay(self):
        self.loading_overlay.stop()

    # --- RUN DEPLOYMENT & SOCKET CHECKS ---
    
    def start_deployment(self):
        self.panels["connection"].save_to_config()
        
        ssh_conf = self.config.get("ssh", {})
        paths_conf = self.config.get("paths", {})
        
        if not ssh_conf.get("host") or not ssh_conf.get("username") or not ssh_conf.get("password"):
            self.show_dialog(self.get_txt("title"), self.get_txt("error_fill_ssh"), "error")
            self.select_tab("connection")
            return
            
        if not paths_conf.get("local_source_path") or not paths_conf.get("remote_target_path"):
            self.show_dialog(self.get_txt("title"), self.get_txt("error_fill_paths"), "error")
            self.select_tab("connection")
            return
            
        local_dir = paths_conf.get("local_source_path")
        if not os.path.exists(local_dir):
            self.show_dialog(self.get_txt("title"), self.get_txt("error_local_path"), "error")
            self.select_tab("connection")
            return

        self.is_deploying = True
        self.cancel_requested = False
        
        # Reset Console Panel widgets
        console_panel = self.panels["console"]
        console_panel.deploy_btn.configure(state="disabled")
        console_panel.cancel_btn.configure(state="normal")
        console_panel.progress_bar.set(0)
        console_panel.percentage_lbl.configure(text="0%")
        console_panel.current_file_lbl.configure(text=f"{self.get_txt('current_file')}: Initializing...")
        console_panel.transferred_val_lbl.configure(text="0.00 B / 0.00 B")
        console_panel.speed_val_lbl.configure(text="Speed: --")
        console_panel.eta_val_lbl.configure(text="ETA: --")
        console_panel.elapsed_val_lbl.configure(text="00:00")
        
        console_panel.clear_console_log()
        console_panel.update_deployment_plan_ui([])
        
        # Enable loading overlay screen during scan
        self.show_loading_overlay("connecting")
        
        # Reset card states to Orange (connecting)
        self.set_glow_state_safe("connecting")
        
        # Spawn Deploy Worker Thread
        self.deploy_thread = threading.Thread(target=self.run_deployment_thread, daemon=True)
        self.deploy_thread.start()

    def request_cancel(self):
        if self.is_deploying:
            self.cancel_requested = True
            self.set_glow_state_safe("failed")
            self.panels["console"].status_val_lbl.configure(text="CANCELLING")
            self.panels["console"].cancel_btn.configure(state="disabled")

    # --- WORKER DEPLOY THREAD ---
    
    def run_deployment_thread(self):
        # Execute the modular thread worker
        run_deployment_thread_action(self)

    # --- UI UPDATE DISPATCHERS ---
    
    def log_safe(self, text, tag_name="normal"):
        self.after(0, lambda: self.panels["console"]._gui_append_log(text, tag_name))

    def set_glow_state_safe(self, state):
        self.after(0, lambda: self._gui_set_glow_state(state))
        
    def _gui_set_glow_state(self, state):
        states = {
            "idle": {"border": BORDER_COLOR, "text": ACCENT_GREEN, "label": self.get_txt("ready")},
            "connecting": {"border": "#F5A524", "text": "#F5A524", "label": self.get_txt("connecting")},
            "uploading": {"border": "#F5A524", "text": "#F5A524", "label": self.get_txt("uploading")},
            "executing": {"border": ACCENT_GREEN, "text": ACCENT_GREEN, "label": self.get_txt("executing")},
            "success": {"border": ACCENT_GREEN, "text": ACCENT_GREEN, "label": self.get_txt("success")},
            "failed": {"border": ERROR_RED, "text": ERROR_RED, "label": self.get_txt("failed")},
            "cancelled": {"border": ERROR_RED, "text": ERROR_RED, "label": self.get_txt("cancelled")}
        }
        config = states.get(state, states["idle"])
        
        self.panels["console"].status_val_lbl.configure(text=config["label"], text_color=config["text"])
        for card in self.panels["console"].metric_cards:
            card.configure(border_color=config["border"])

    def set_current_file_safe(self, file_text):
        display_text = file_text
        if len(file_text) > 85:
            display_text = file_text[:40] + "..." + file_text[-40:]
        self.after(0, lambda: self.panels["console"].set_current_file_safe(display_text))

    def update_progress_safe(self, percentage, speed_str, eta_str, progress_val, transferred_str, elapsed_val="00:00"):
        self.after(0, lambda: self.panels["console"]._gui_update_progress(percentage, speed_str, eta_str, progress_val, transferred_str, elapsed_val))

    def reset_ui_after_deploy(self):
        self.is_deploying = False
        self.panels["console"].deploy_btn.configure(state="normal")
        self.panels["console"].cancel_btn.configure(state="disabled")

    # --- CLOSE LIFE-CYCLE PROTOCOLS ---
    
    def on_close(self):
        if self.is_deploying:
            self.show_confirm(self.get_txt("title"), self.get_txt("confirm_exit"), self.confirm_close_callback)
        else:
            self.final_cleanup_and_exit()
            
    def confirm_close_callback(self, result):
        if result:
            self.cancel_requested = True
            self.final_cleanup_and_exit()

    def final_cleanup_and_exit(self):
        self.cancel_requested = True
        try:
            self.destroy()
        except:
            pass
        os._exit(0)

if __name__ == "__main__":
    app = DeploymentApp()
    app.mainloop()
