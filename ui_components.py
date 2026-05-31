import customtkinter as ctk
from styles import (
    BG_COLOR, CARD_BG, BORDER_COLOR, ACCENT_GREEN, ACCENT_GREEN_HOVER, 
    TEXT_BRIGHT, TEXT_MUTED, ERROR_RED, ERROR_RED_HOVER, BTN_SECONDARY, BTN_SECONDARY_HOVER
)

# --- CUSTOM MODAL POPUPS (SUPABASE BRAND ALIGNED) ---

class CustomDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, message, dialog_type="info", callback=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x200")
        self.resizable(False, False)
        self.configure(fg_color=BG_COLOR)
        self.transient(parent)
        self.grab_set()
        
        # Center dialog relative to parent
        self.center_on_parent(parent)
        
        icon_map = {
            "success": ("✅", ACCENT_GREEN),
            "warning": ("⚠️", "#F5A524"),
            "error": ("❌", ERROR_RED),
            "info": ("ℹ️", "#8B5CF6")
        }
        icon, color = icon_map.get(dialog_type, icon_map["info"])
        
        # Card Background
        content_frame = ctk.CTkFrame(self, fg_color=CARD_BG, border_width=1, border_color=BORDER_COLOR, corner_radius=14)
        content_frame.pack(fill="both", expand=True, padx=14, pady=14)
        
        icon_lbl = ctk.CTkLabel(content_frame, text=icon, font=ctk.CTkFont(size=32), text_color=color)
        icon_lbl.pack(pady=(18, 5))
        
        msg_lbl = ctk.CTkLabel(content_frame, text=message, font=parent.body_font, text_color=TEXT_BRIGHT, wraplength=340, justify="center")
        msg_lbl.pack(pady=5, padx=20)
        
        ok_btn = ctk.CTkButton(
            content_frame, 
            text="OK / حسناً", 
            font=parent.small_font,
            width=110, 
            height=32,
            fg_color=ACCENT_GREEN if dialog_type != "error" else ERROR_RED, 
            hover_color=ACCENT_GREEN_HOVER if dialog_type != "error" else ERROR_RED_HOVER,
            text_color=("#FFFFFF", "#121212") if dialog_type != "error" else TEXT_BRIGHT,
            corner_radius=8,
            command=self.on_ok
        )
        ok_btn.pack(pady=(12, 15))
        self.callback = callback
        
    def center_on_parent(self, parent):
        parent.update_idletasks()
        px = parent.winfo_x()
        py = parent.winfo_y()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        x = px + (pw // 2) - (400 // 2)
        y = py + (ph // 2) - (200 // 2)
        self.geometry(f"400x200+{x}+{y}")
        
    def on_ok(self):
        self.grab_release()
        self.destroy()
        if self.callback:
            self.callback()

class CustomConfirmDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, message, callback):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x200")
        self.resizable(False, False)
        self.configure(fg_color=BG_COLOR)
        self.transient(parent)
        self.grab_set()
        
        self.center_on_parent(parent)
        self.callback = callback
        
        content_frame = ctk.CTkFrame(self, fg_color=CARD_BG, border_width=1, border_color=BORDER_COLOR, corner_radius=14)
        content_frame.pack(fill="both", expand=True, padx=14, pady=14)
        
        icon_lbl = ctk.CTkLabel(content_frame, text="❓", font=ctk.CTkFont(size=32))
        icon_lbl.pack(pady=(18, 5))
        
        msg_lbl = ctk.CTkLabel(content_frame, text=message, font=parent.body_font, text_color=TEXT_BRIGHT, wraplength=340, justify="center")
        msg_lbl.pack(pady=5, padx=20)
        
        btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        btn_frame.pack(pady=(12, 15))
        
        yes_btn = ctk.CTkButton(
            btn_frame, 
            text="Yes / نعم", 
            font=parent.small_font,
            width=90, 
            height=32,
            fg_color=ACCENT_GREEN, 
            hover_color=ACCENT_GREEN_HOVER,
            text_color=("#FFFFFF", "#121212"),
            corner_radius=8,
            command=self.on_yes
        )
        yes_btn.pack(side="left", padx=10)
        
        no_btn = ctk.CTkButton(
            btn_frame, 
            text="No / لا", 
            font=parent.small_font,
            width=90, 
            height=32,
            fg_color=BTN_SECONDARY, 
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_BRIGHT,
            corner_radius=8,
            command=self.on_no
        )
        no_btn.pack(side="right", padx=10)
        
    def center_on_parent(self, parent):
        parent.update_idletasks()
        px = parent.winfo_x()
        py = parent.winfo_y()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        x = px + (pw // 2) - (400 // 2)
        y = py + (ph // 2) - (200 // 2)
        self.geometry(f"400x200+{x}+{y}")
        
    def on_yes(self):
        self.grab_release()
        self.destroy()
        if self.callback:
            self.callback(True)
            
    def on_no(self):
        self.grab_release()
        self.destroy()
        if self.callback:
            self.callback(False)

# --- OVERLAY LOADING SHIELD ---

class OverlayLoadingFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=BG_COLOR, corner_radius=0)
        self.app = app
        
        container = ctk.CTkFrame(self, fg_color=CARD_BG, border_width=1, border_color=BORDER_COLOR, corner_radius=16)
        container.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.6, relheight=0.4)
        
        self.spinner = ctk.CTkProgressBar(container, mode="indeterminate", progress_color=ACCENT_GREEN, fg_color=BORDER_COLOR, height=10, corner_radius=5)
        self.spinner.pack(fill="x", padx=40, pady=(45, 10))
        
        self.message_lbl = ctk.CTkLabel(container, text="", font=app.header_font, text_color=TEXT_BRIGHT)
        self.message_lbl.pack(pady=10)
        
        self.sub_lbl = ctk.CTkLabel(container, text="Please wait / يرجى الانتظار...", font=app.body_font, text_color=TEXT_MUTED)
        self.sub_lbl.pack(pady=(0, 20))
        
        # Block mouse events on underlying window
        self.bind("<Button-1>", lambda e: "break")

    def start(self, message_text):
        self.message_lbl.configure(text=message_text)
        self.spinner.start()
        self.place(relx=0, rely=0, relwidth=1, relheight=1)

    def stop(self):
        self.spinner.stop()
        self.place_forget()
