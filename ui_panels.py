import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

from styles import (
    BG_COLOR, CARD_BG, BORDER_COLOR, ACCENT_GREEN, ACCENT_GREEN_HOVER, 
    TEXT_BRIGHT, TEXT_MUTED, ERROR_RED, ERROR_RED_HOVER, BTN_SECONDARY, BTN_SECONDARY_HOVER,
    get_theme_color
)
from config import save_config_data
from helpers import format_size

# --- MODULAR PANEL CUSTOM CLASSES (FRAME-BASED ARCHITECTURE) ---

class ConnectionPanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.app = app
        
        # Title
        self.title_lbl = ctk.CTkLabel(self, text="", font=app.title_font, text_color=TEXT_BRIGHT, justify="left", anchor="w")
        self.title_lbl.pack(fill="x", pady=(0, 20))
        
        # Server Connection Card
        self.ssh_card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        self.ssh_card.pack(fill="x", pady=10)
        
        self.ssh_title = ctk.CTkLabel(self.ssh_card, text="", font=app.header_font, text_color=TEXT_BRIGHT)
        self.ssh_title.grid(row=0, column=0, columnspan=3, sticky="w", padx=20, pady=(20, 15))
        
        self.host_lbl = ctk.CTkLabel(self.ssh_card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.host_lbl.grid(row=1, column=0, sticky="w", padx=20, pady=6)
        self.host_entry = ctk.CTkEntry(self.ssh_card, fg_color=BG_COLOR, border_color=BORDER_COLOR, corner_radius=8, width=380, height=36)
        self.host_entry.insert(0, app.config["ssh"].get("host", ""))
        self.host_entry.grid(row=1, column=1, sticky="w", padx=10, pady=6)
        
        self.port_lbl = ctk.CTkLabel(self.ssh_card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.port_lbl.grid(row=2, column=0, sticky="w", padx=20, pady=6)
        self.port_entry = ctk.CTkEntry(self.ssh_card, fg_color=BG_COLOR, border_color=BORDER_COLOR, corner_radius=8, width=120, height=36)
        self.port_entry.insert(0, str(app.config["ssh"].get("port", 22)))
        self.port_entry.grid(row=2, column=1, sticky="w", padx=10, pady=6)
        
        self.user_lbl = ctk.CTkLabel(self.ssh_card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.user_lbl.grid(row=3, column=0, sticky="w", padx=20, pady=6)
        self.username_entry = ctk.CTkEntry(self.ssh_card, fg_color=BG_COLOR, border_color=BORDER_COLOR, corner_radius=8, width=380, height=36)
        self.username_entry.insert(0, app.config["ssh"].get("username", ""))
        self.username_entry.grid(row=3, column=1, sticky="w", padx=10, pady=6)
        
        self.pass_lbl = ctk.CTkLabel(self.ssh_card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.pass_lbl.grid(row=4, column=0, sticky="w", padx=20, pady=6)
        self.password_entry = ctk.CTkEntry(self.ssh_card, fg_color=BG_COLOR, border_color=BORDER_COLOR, corner_radius=8, width=380, height=36, show="*")
        self.password_entry.insert(0, app.config["ssh"].get("password", ""))
        self.password_entry.grid(row=4, column=1, sticky="w", padx=10, pady=6)
        
        self.pass_toggle = ctk.CTkCheckBox(
            self.ssh_card, 
            text="", 
            font=app.body_font,
            text_color=TEXT_MUTED, 
            command=self.toggle_password_visibility,
            fg_color=ACCENT_GREEN, 
            hover_color=ACCENT_GREEN_HOVER, 
            border_color="#3F3F46"
        )
        self.pass_toggle.grid(row=4, column=2, padx=10, pady=6)
        
        # Spacer
        ctk.CTkLabel(self.ssh_card, text="", height=5).grid(row=5, column=0)
        
        # Paths Settings Card
        self.paths_card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        self.paths_card.pack(fill="x", pady=10)
        
        self.paths_title = ctk.CTkLabel(self.paths_card, text="", font=app.header_font, text_color=TEXT_BRIGHT)
        self.paths_title.grid(row=0, column=0, columnspan=3, sticky="w", padx=20, pady=(20, 15))
        
        self.local_lbl = ctk.CTkLabel(self.paths_card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.local_lbl.grid(row=1, column=0, sticky="w", padx=20, pady=6)
        self.local_path_entry = ctk.CTkEntry(self.paths_card, fg_color=BG_COLOR, border_color=BORDER_COLOR, corner_radius=8, width=380, height=36)
        self.local_path_entry.insert(0, app.config["paths"].get("local_source_path", ""))
        self.local_path_entry.grid(row=1, column=1, sticky="w", padx=10, pady=6)
        
        self.browse_btn = ctk.CTkButton(
            self.paths_card, 
            text="", 
            font=app.body_font,
            width=110, 
            height=36,
            fg_color=BTN_SECONDARY, 
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_BRIGHT,
            command=self.browse_local_path
        )
        self.browse_btn.grid(row=1, column=2, padx=10, pady=6)
        
        self.remote_lbl = ctk.CTkLabel(self.paths_card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.remote_lbl.grid(row=2, column=0, sticky="w", padx=20, pady=6)
        self.remote_path_entry = ctk.CTkEntry(self.paths_card, fg_color=BG_COLOR, border_color=BORDER_COLOR, corner_radius=8, width=380, height=36)
        self.remote_path_entry.insert(0, app.config["paths"].get("remote_target_path", ""))
        self.remote_path_entry.grid(row=2, column=1, sticky="w", padx=10, pady=6)
        
        # Spacer
        ctk.CTkLabel(self.paths_card, text="", height=5).grid(row=3, column=0)
        
        # Save Button
        self.save_btn = ctk.CTkButton(
            self, 
            text="", 
            font=app.header_font,
            height=40,
            width=180,
            fg_color=ACCENT_GREEN, 
            hover_color=ACCENT_GREEN_HOVER,
            text_color=("#FFFFFF", "#121212"),
            corner_radius=8,
            command=self.save_config_from_ui_notify
        )
        self.save_btn.pack(pady=20, anchor="w")
        
        self.update_ui_texts()

    def toggle_password_visibility(self):
        if self.pass_toggle.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    def browse_local_path(self):
        initial = self.local_path_entry.get().strip() or "."
        folder = filedialog.askdirectory(initialdir=initial)
        if folder:
            self.local_path_entry.delete(0, tk.END)
            self.local_path_entry.insert(0, folder)
            self.save_to_config()

    def save_to_config(self):
        self.app.config["ssh"]["host"] = self.host_entry.get().strip()
        try:
            self.app.config["ssh"]["port"] = int(self.port_entry.get().strip())
        except ValueError:
            self.app.config["ssh"]["port"] = 22
            
        self.app.config["ssh"]["username"] = self.username_entry.get().strip()
        self.app.config["ssh"]["password"] = self.password_entry.get()
        self.app.config["paths"]["local_source_path"] = self.local_path_entry.get().strip()
        self.app.config["paths"]["remote_target_path"] = self.remote_path_entry.get().strip()
        
        save_config_data(self.app.config)

    def save_config_from_ui_notify(self):
        self.save_to_config()
        self.app.show_dialog(self.app.get_txt("title"), self.app.get_txt("success_saved"), "success")

    def update_ui_texts(self):
        self.title_lbl.configure(text=self.app.get_txt("title_conn"))
        self.ssh_title.configure(text=self.app.get_txt("card_ssh"))
        self.host_lbl.configure(text=self.app.get_txt("host"))
        self.port_lbl.configure(text=self.app.get_txt("port"))
        self.user_lbl.configure(text=self.app.get_txt("username"))
        self.pass_lbl.configure(text=self.app.get_txt("password"))
        self.pass_toggle.configure(text=self.app.get_txt("show_password"))
        self.paths_title.configure(text=self.app.get_txt("card_paths"))
        self.local_lbl.configure(text=self.app.get_txt("local_path"))
        self.remote_lbl.configure(text=self.app.get_txt("remote_path"))
        self.browse_btn.configure(text=self.app.get_txt("browse"))
        self.save_btn.configure(text=self.app.get_txt("save_settings"))


class ExclusionsPanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.app = app
        
        self.title_lbl = ctk.CTkLabel(self, text="", font=app.title_font, text_color=TEXT_BRIGHT)
        self.title_lbl.pack(anchor="w", pady=(0, 5))
        
        self.sub_lbl = ctk.CTkLabel(self, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.sub_lbl.pack(anchor="w", pady=(0, 20))
        
        # Exclusions tag frame
        self.exclusions_scroll_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color=CARD_BG, 
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
            height=360
        )
        self.exclusions_scroll_frame.pack(fill="both", expand=True, padx=2, pady=5)
        
        add_frame = ctk.CTkFrame(self, fg_color="transparent")
        add_frame.pack(fill="x", pady=(15, 0))
        
        self.new_pattern_entry = ctk.CTkEntry(
            add_frame, 
            placeholder_text="",
            fg_color=BG_COLOR, 
            border_color=BORDER_COLOR, 
            corner_radius=8,
            height=38
        )
        self.new_pattern_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.new_pattern_entry.bind("<Return>", lambda e: self.add_exclusion())
        
        self.add_btn = ctk.CTkButton(
            add_frame, 
            text="", 
            font=app.body_font,
            height=38,
            width=140,
            fg_color=ACCENT_GREEN, 
            hover_color=ACCENT_GREEN_HOVER,
            text_color=("#FFFFFF", "#121212"),
            corner_radius=8,
            command=self.add_exclusion
        )
        self.add_btn.pack(side="right")
        
        self.refresh_exclusions_list()
        self.update_ui_texts()

    def refresh_exclusions_list(self):
        for widget in self.exclusions_scroll_frame.winfo_children():
            widget.destroy()
            
        patterns = self.app.config.get("options", {}).get("exclude_patterns", [])
        if not patterns:
            self.empty_lbl = ctk.CTkLabel(
                self.exclusions_scroll_frame,
                text=self.app.get_txt("no_exclusions"),
                text_color=TEXT_MUTED,
                font=self.app.body_font
            )
            self.empty_lbl.pack(pady=40)
            return
            
        columns_count = 3
        for c in range(columns_count):
            self.exclusions_scroll_frame.grid_columnconfigure(c, weight=1)
            
        for i, pattern in enumerate(patterns):
            row = i // columns_count
            col = i % columns_count
            
            item_frame = ctk.CTkFrame(
                self.exclusions_scroll_frame,
                fg_color=BG_COLOR,
                corner_radius=8,
                border_width=1,
                border_color=BORDER_COLOR
            )
            item_frame.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
            
            lbl = ctk.CTkLabel(
                item_frame,
                text=pattern,
                text_color=TEXT_BRIGHT,
                font=self.app.body_font,
                anchor="w"
            )
            lbl.pack(side="left", padx=(12, 6), pady=6)
            
            # Interactive larger icon button
            del_btn = ctk.CTkButton(
                item_frame,
                text="✕",
                width=24,
                height=24,
                fg_color="transparent",
                hover_color=ERROR_RED,
                text_color=TEXT_MUTED,
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                command=lambda pat=pattern: self.delete_exclusion(pat)
            )
            del_btn.pack(side="right", padx=(4, 8))

    def add_exclusion(self):
        pattern = self.new_pattern_entry.get().strip()
        if not pattern:
            return
            
        patterns = self.app.config.get("options", {}).get("exclude_patterns", [])
        if pattern not in patterns:
            patterns.append(pattern)
            self.app.config["options"]["exclude_patterns"] = patterns
            save_config_data(self.app.config)
            self.refresh_exclusions_list()
            self.new_pattern_entry.delete(0, tk.END)

    def delete_exclusion(self, pattern):
        patterns = self.app.config.get("options", {}).get("exclude_patterns", [])
        if pattern in patterns:
            patterns.remove(pattern)
            self.app.config["options"]["exclude_patterns"] = patterns
            save_config_data(self.app.config)
            self.refresh_exclusions_list()

    def update_ui_texts(self):
        self.title_lbl.configure(text=self.app.get_txt("title_excl"))
        self.sub_lbl.configure(text=self.app.get_txt("sub_excl"))
        self.new_pattern_entry.configure(placeholder_text=self.app.get_txt("placeholder_excl"))
        self.add_btn.configure(text=self.app.get_txt("add_pattern"))
        if hasattr(self, "empty_lbl") and self.empty_lbl.winfo_exists():
            self.empty_lbl.configure(text=self.app.get_txt("no_exclusions"))


class CommandsPanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.app = app
        
        self.title_lbl = ctk.CTkLabel(self, text="", font=app.title_font, text_color=TEXT_BRIGHT)
        self.title_lbl.pack(anchor="w", pady=(0, 5))
        
        self.sub_lbl = ctk.CTkLabel(self, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.sub_lbl.pack(anchor="w", pady=(0, 20))
        
        self.commands_scroll_frame = ctk.CTkScrollableFrame(
            self, 
            fg_color=CARD_BG, 
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR,
            height=360
        )
        self.commands_scroll_frame.pack(fill="both", expand=True, padx=2, pady=5)
        
        add_frame = ctk.CTkFrame(self, fg_color="transparent")
        add_frame.pack(fill="x", pady=(15, 0))
        
        self.new_command_entry = ctk.CTkEntry(
            add_frame, 
            placeholder_text="",
            fg_color=BG_COLOR, 
            border_color=BORDER_COLOR, 
            corner_radius=8,
            height=38
        )
        self.new_command_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.new_command_entry.bind("<Return>", lambda e: self.add_command())
        
        self.add_btn = ctk.CTkButton(
            add_frame, 
            text="", 
            font=app.body_font,
            height=38,
            width=140,
            fg_color=ACCENT_GREEN, 
            hover_color=ACCENT_GREEN_HOVER,
            text_color=("#FFFFFF", "#121212"),
            corner_radius=8,
            command=self.add_command
        )
        self.add_btn.pack(side="right")
        
        self.refresh_commands_list()
        self.update_ui_texts()

    def refresh_commands_list(self):
        for widget in self.commands_scroll_frame.winfo_children():
            widget.destroy()
            
        commands = self.app.config.get("commands", [])
        if not commands:
            self.empty_lbl = ctk.CTkLabel(
                self.commands_scroll_frame,
                text=self.app.get_txt("no_commands"),
                text_color=TEXT_MUTED,
                font=self.app.body_font
            )
            self.empty_lbl.pack(pady=40)
            return
            
        for i, cmd in enumerate(commands):
            row_frame = ctk.CTkFrame(
                self.commands_scroll_frame,
                fg_color=BG_COLOR,
                corner_radius=8,
                border_width=1,
                border_color=BORDER_COLOR
            )
            row_frame.pack(fill="x", padx=10, pady=5)
            
            lbl = ctk.CTkLabel(
                row_frame,
                text=f"{i+1}. {cmd}",
                text_color=TEXT_BRIGHT,
                font=self.app.body_font,
                anchor="w",
                justify="left"
            )
            lbl.pack(side="left", padx=15, pady=8, fill="x", expand=True)
            
            # Interactive Up arrow
            up_btn = ctk.CTkButton(
                row_frame,
                text="▲",
                width=28,
                height=28,
                fg_color=BTN_SECONDARY,
                hover_color=BTN_SECONDARY_HOVER,
                text_color=TEXT_BRIGHT,
                command=lambda idx=i: self.move_command_up(idx)
            )
            up_btn.pack(side="right", padx=3)
            if i == 0:
                up_btn.configure(state="disabled", fg_color="transparent")
                
            # Interactive Down arrow
            down_btn = ctk.CTkButton(
                row_frame,
                text="▼",
                width=28,
                height=28,
                fg_color=BTN_SECONDARY,
                hover_color=BTN_SECONDARY_HOVER,
                text_color=TEXT_BRIGHT,
                command=lambda idx=i: self.move_command_down(idx)
            )
            down_btn.pack(side="right", padx=3)
            if i == len(commands) - 1:
                down_btn.configure(state="disabled", fg_color="transparent")
                
            # Interactive Delete button (colored error red)
            del_btn = ctk.CTkButton(
                row_frame,
                text="🗑️",
                width=28,
                height=28,
                fg_color=ERROR_RED,
                hover_color=ERROR_RED_HOVER,
                text_color=TEXT_BRIGHT,
                command=lambda idx=i: self.delete_command(idx)
            )
            del_btn.pack(side="right", padx=(3, 10))

    def move_command_up(self, index):
        if index > 0:
            commands = self.app.config.get("commands", [])
            commands[index], commands[index - 1] = commands[index - 1], commands[index]
            self.app.config["commands"] = commands
            save_config_data(self.app.config)
            self.refresh_commands_list()

    def move_command_down(self, index):
        commands = self.app.config.get("commands", [])
        if index < len(commands) - 1:
            commands[index], commands[index + 1] = commands[index + 1], commands[index]
            self.app.config["commands"] = commands
            save_config_data(self.app.config)
            self.refresh_commands_list()

    def delete_command(self, index):
        commands = self.app.config.get("commands", [])
        if 0 <= index < len(commands):
            del commands[index]
            self.app.config["commands"] = commands
            save_config_data(self.app.config)
            self.refresh_commands_list()

    def add_command(self):
        cmd = self.new_command_entry.get().strip()
        if not cmd:
            return
            
        commands = self.app.config.get("commands", [])
        commands.append(cmd)
        self.app.config["commands"] = commands
        save_config_data(self.app.config)
        self.refresh_commands_list()
        self.new_command_entry.delete(0, tk.END)

    def update_ui_texts(self):
        self.title_lbl.configure(text=self.app.get_txt("title_cmd"))
        self.sub_lbl.configure(text=self.app.get_txt("sub_cmd"))
        self.new_command_entry.configure(placeholder_text=self.app.get_txt("placeholder_cmd"))
        self.add_btn.configure(text=self.app.get_txt("add_command"))
        if hasattr(self, "empty_lbl") and self.empty_lbl.winfo_exists():
            self.empty_lbl.configure(text=self.app.get_txt("no_commands"))


class ConsolePanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.app = app
        
        self.title_lbl = ctk.CTkLabel(self, text="", font=app.title_font, text_color=TEXT_BRIGHT)
        self.title_lbl.pack(anchor="w", pady=(0, 15))
        
        # Metrics Cards Grid
        metrics_frame = ctk.CTkFrame(self, fg_color="transparent")
        metrics_frame.pack(fill="x", pady=5)
        metrics_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.metric_cards = []
        
        # 1. Status Card
        self.status_card = ctk.CTkFrame(metrics_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color=ACCENT_GREEN)
        self.status_card.grid(row=0, column=0, padx=6, pady=2, sticky="nsew")
        self.metric_cards.append(self.status_card)
        self.status_title = ctk.CTkLabel(self.status_card, text="", font=app.small_font, text_color=TEXT_MUTED)
        self.status_title.pack(padx=15, pady=(12, 2), anchor="w")
        self.status_val_lbl = ctk.CTkLabel(self.status_card, text="READY", font=app.header_font, text_color=ACCENT_GREEN)
        self.status_val_lbl.pack(padx=15, pady=(0, 12), anchor="w")
        
        # 2. Transferred Card
        self.size_card = ctk.CTkFrame(metrics_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color=ACCENT_GREEN)
        self.size_card.grid(row=0, column=1, padx=6, pady=2, sticky="nsew")
        self.metric_cards.append(self.size_card)
        self.size_title = ctk.CTkLabel(self.size_card, text="", font=app.small_font, text_color=TEXT_MUTED)
        self.size_title.pack(padx=15, pady=(12, 2), anchor="w")
        self.transferred_val_lbl = ctk.CTkLabel(self.size_card, text="0.00 B / 0.00 B", font=app.header_font, text_color=TEXT_BRIGHT)
        self.transferred_val_lbl.pack(padx=15, pady=(0, 12), anchor="w")
        
        # 3. Speed Card
        self.speed_card = ctk.CTkFrame(metrics_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color=ACCENT_GREEN)
        self.speed_card.grid(row=0, column=2, padx=6, pady=2, sticky="nsew")
        self.metric_cards.append(self.speed_card)
        self.speed_title = ctk.CTkLabel(self.speed_card, text="", font=app.small_font, text_color=TEXT_MUTED)
        self.speed_title.pack(padx=15, pady=(12, 2), anchor="w")
        self.speed_val_lbl = ctk.CTkLabel(self.speed_card, text="Speed: 0 B/s", font=app.header_font, text_color=TEXT_BRIGHT)
        self.speed_val_lbl.pack(padx=15, pady=0, anchor="w")
        self.eta_val_lbl = ctk.CTkLabel(self.speed_card, text="ETA: 00:00", font=app.small_font, text_color=TEXT_MUTED)
        self.eta_val_lbl.pack(padx=15, pady=(0, 10), anchor="w")
        
        # 4. Time Card
        self.time_card = ctk.CTkFrame(metrics_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color=ACCENT_GREEN)
        self.time_card.grid(row=0, column=3, padx=6, pady=2, sticky="nsew")
        self.metric_cards.append(self.time_card)
        self.time_title = ctk.CTkLabel(self.time_card, text="", font=app.small_font, text_color=TEXT_MUTED)
        self.time_title.pack(padx=15, pady=(12, 2), anchor="w")
        self.elapsed_val_lbl = ctk.CTkLabel(self.time_card, text="00:00", font=app.header_font, text_color=TEXT_BRIGHT)
        self.elapsed_val_lbl.pack(padx=15, pady=(0, 12), anchor="w")
        
        # Progress
        progress_frame = ctk.CTkFrame(self, fg_color="transparent")
        progress_frame.pack(fill="x", pady=10)
        self.percentage_lbl = ctk.CTkLabel(progress_frame, text="0%", font=app.header_font, text_color=TEXT_BRIGHT)
        self.percentage_lbl.pack(side="right", padx=(10, 0))
        self.progress_bar = ctk.CTkProgressBar(progress_frame, fg_color=BTN_SECONDARY, progress_color=ACCENT_GREEN, height=12, corner_radius=6)
        self.progress_bar.pack(side="left", fill="x", expand=True)
        self.progress_bar.set(0)
        
        self.current_file_lbl = ctk.CTkLabel(self, text="", font=app.body_font, text_color=TEXT_MUTED, anchor="w")
        self.current_file_lbl.pack(fill="x", pady=(0, 5), padx=5)
        
        # Tab View Logs / Plan
        self.console_tabview = ctk.CTkTabview(
            self, 
            fg_color=BG_COLOR, 
            segmented_button_selected_color=ACCENT_GREEN,
            segmented_button_selected_hover_color=ACCENT_GREEN_HOVER,
            segmented_button_unselected_color=BTN_SECONDARY,
            text_color=("#FFFFFF", "#121212")
        )
        self.console_tabview.pack(fill="both", expand=True, padx=2, pady=5)
        self.console_tabview._segmented_button.configure(text_color_disabled=TEXT_BRIGHT, text_color=TEXT_BRIGHT)
        
        self.tab_logs = self.console_tabview.add("🖥️ Terminal Log")
        self.tab_plan = self.console_tabview.add("📋 Deployment Plan")
        
        # --- TAB 1: LOGS ---
        toolbar = ctk.CTkFrame(self.tab_logs, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 8))
        self.log_title_lbl = ctk.CTkLabel(toolbar, text="", font=app.small_font, text_color=TEXT_MUTED)
        self.log_title_lbl.pack(side="left", padx=5)
        
        self.clear_btn = ctk.CTkButton(
            toolbar,
            text="",
            font=app.small_font,
            width=90,
            height=28,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_BRIGHT,
            command=self.clear_console_log
        )
        self.clear_btn.pack(side="right", padx=5)
        
        self.copy_btn = ctk.CTkButton(
            toolbar,
            text="",
            font=app.small_font,
            width=90,
            height=28,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            text_color=TEXT_BRIGHT,
            command=self.copy_console_log
        )
        self.copy_btn.pack(side="right", padx=5)
        
        self.console_textbox = ctk.CTkTextbox(
            self.tab_logs, 
            fg_color=BG_COLOR, 
            border_color=BORDER_COLOR,
            border_width=1,
            corner_radius=12, 
            font=app.mono_font,
            text_color=TEXT_BRIGHT
        )
        self.console_textbox.pack(fill="both", expand=True)
        self.console_textbox.configure(state="disabled")
        
        # Set colors using the get_theme_color helper to prevent native tag configure crashes
        self.configure_tag_colors()
        
        # --- TAB 2: PLAN ---
        self.plan_scroll_frame = ctk.CTkScrollableFrame(
            self.tab_plan,
            fg_color=CARD_BG,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_COLOR
        )
        self.plan_scroll_frame.pack(fill="both", expand=True)
        self.update_deployment_plan_ui([])
        
        # Control Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(15, 0))
        
        self.deploy_btn = ctk.CTkButton(
            btn_frame, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            height=44,
            fg_color=ACCENT_GREEN, 
            hover_color=ACCENT_GREEN_HOVER,
            text_color=("#FFFFFF", "#121212"),
            corner_radius=8,
            command=app.start_deployment
        )
        self.deploy_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.cancel_btn = ctk.CTkButton(
            btn_frame, 
            text="", 
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            width=150,
            height=44,
            fg_color=ERROR_RED, 
            hover_color=ERROR_RED_HOVER,
            text_color=TEXT_BRIGHT,
            corner_radius=8,
            state="disabled",
            command=app.request_cancel
        )
        self.cancel_btn.pack(side="right")
        
        self.update_ui_texts()

    def configure_tag_colors(self):
        """Converts theme tuples into single strings for native Tkinter tag_config calls."""
        self.console_textbox.tag_config("error", foreground=get_theme_color(ERROR_RED))
        self.console_textbox.tag_config("success", foreground=get_theme_color(ACCENT_GREEN))
        self.console_textbox.tag_config("warning", foreground="#F5A524")
        self.console_textbox.tag_config("info", foreground=get_theme_color(TEXT_MUTED))
        self.console_textbox.tag_config("cmd", foreground="#6EE7B7")

    def copy_console_log(self):
        log_content = self.console_textbox.get("1.0", "end-1c")
        self.clipboard_clear()
        self.clipboard_append(log_content)
        self.app.show_dialog(self.app.get_txt("title"), self.app.get_txt("copy_success"), "success")

    def clear_console_log(self):
        self.console_textbox.configure(state="normal")
        self.console_textbox.delete("1.0", "end")
        self.console_textbox.configure(state="disabled")

    def _gui_append_log(self, text, tag_name):
        self.console_textbox.configure(state="normal")
        self.console_textbox.insert("end", text, tag_name)
        self.console_textbox.see("end")
        self.console_textbox.configure(state="disabled")

    def _gui_update_progress(self, percentage, speed_str, eta_str, progress_val, transferred_str, elapsed_val):
        self.progress_bar.set(progress_val)
        self.percentage_lbl.configure(text=f"{int(percentage * 100)}%")
        self.transferred_val_lbl.configure(text=transferred_str)
        self.speed_val_lbl.configure(text=speed_str)
        self.eta_val_lbl.configure(text=eta_str)
        self.elapsed_val_lbl.configure(text=elapsed_val)

    def set_current_file_safe(self, path_text):
        self.current_file_lbl.configure(text=f"{self.app.get_txt('current_file')}: {path_text}")

    def update_deployment_plan_ui(self, files_list):
        for widget in self.plan_scroll_frame.winfo_children():
            widget.destroy()
            
        if not files_list:
            self.plan_empty_lbl = ctk.CTkLabel(
                self.plan_scroll_frame,
                text=self.app.get_txt("plan_empty"),
                text_color=TEXT_MUTED,
                font=self.app.body_font
            )
            self.plan_empty_lbl.pack(pady=45)
            return
            
        # Headers
        header_frame = ctk.CTkFrame(self.plan_scroll_frame, fg_color=BG_COLOR, corner_radius=6)
        header_frame.pack(fill="x", padx=10, pady=5)
        
        self.col_act = ctk.CTkLabel(header_frame, text=self.app.get_txt("action_lbl"), font=self.app.small_font, text_color=TEXT_MUTED, width=100, anchor="w")
        self.col_act.pack(side="left", padx=10, pady=5)
        self.col_path = ctk.CTkLabel(header_frame, text=self.app.get_txt("path_lbl"), font=self.app.small_font, text_color=TEXT_MUTED, anchor="w")
        self.col_path.pack(side="left", fill="x", expand=True, padx=10, pady=5)
        self.col_size = ctk.CTkLabel(header_frame, text=self.app.get_txt("size_lbl"), font=self.app.small_font, text_color=TEXT_MUTED, width=100, anchor="e")
        self.col_size.pack(side="right", padx=10, pady=5)
        
        # Rows
        for item in files_list:
            row_frame = ctk.CTkFrame(self.plan_scroll_frame, fg_color="transparent")
            row_frame.pack(fill="x", padx=10, pady=3)
            
            action = item["action"]
            badge_color = ACCENT_GREEN if action == "NEW" else "#F5A524"
            badge_lbl = ctk.CTkLabel(
                row_frame,
                text=action,
                font=self.app.small_font,
                text_color=badge_color,
                width=100,
                anchor="w"
            )
            badge_lbl.pack(side="left", padx=10, pady=2)
            
            path_lbl = ctk.CTkLabel(
                row_frame,
                text=item["relative_path"],
                font=self.app.body_font,
                text_color=TEXT_BRIGHT,
                anchor="w"
            )
            path_lbl.pack(side="left", fill="x", expand=True, padx=10, pady=2)
            
            size_lbl = ctk.CTkLabel(
                row_frame,
                text=format_size(item["size"]),
                font=self.app.body_font,
                text_color=TEXT_MUTED,
                width=100,
                anchor="e"
            )
            size_lbl.pack(side="right", padx=10, pady=2)

    def update_ui_texts(self):
        self.title_lbl.configure(text=self.app.get_txt("title_console"))
        self.status_title.configure(text=self.app.get_txt("status"))
        self.size_title.configure(text=self.app.get_txt("transferred"))
        self.speed_title.configure(text=self.app.get_txt("speed_eta"))
        self.time_title.configure(text=self.app.get_txt("elapsed_time"))
        self.current_file_lbl.configure(text=f"{self.app.get_txt('current_file')}: None")
        
        # Tabs
        self.console_tabview._segmented_button.insert(0, self.app.get_txt("plan_tab_log"))
        self.console_tabview._segmented_button.insert(1, self.app.get_txt("plan_tab_queue"))
        # Delete old tab references dynamically from buttons to clear duplication
        self.console_tabview._segmented_button.delete(self.app.get_txt("plan_tab_log"))
        self.console_tabview._segmented_button.delete(self.app.get_txt("plan_tab_queue"))
        
        # Toolbar
        self.log_title_lbl.configure(text=self.app.get_txt("log_toolbar"))
        self.clear_btn.configure(text=self.app.get_txt("clear"))
        self.copy_btn.configure(text=self.app.get_txt("copy"))
        
        # Buttons
        self.deploy_btn.configure(text=self.app.get_txt("start_deploy"))
        self.cancel_btn.configure(text=self.app.get_txt("cancel"))
        
        if hasattr(self, "plan_empty_lbl") and self.plan_empty_lbl.winfo_exists():
            self.plan_empty_lbl.configure(text=self.app.get_txt("plan_empty"))
        if hasattr(self, "col_act") and self.col_act.winfo_exists():
            self.col_act.configure(text=self.app.get_txt("action_lbl"))
            self.col_path.configure(text=self.app.get_txt("path_lbl"))
            self.col_size.configure(text=self.app.get_txt("size_lbl"))


class SettingsPanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.parent = parent
        self.app = app
        
        self.title_lbl = ctk.CTkLabel(self, text="", font=app.title_font, text_color=TEXT_BRIGHT)
        self.title_lbl.pack(anchor="w", pady=(0, 20))
        
        self.card = ctk.CTkFrame(self, fg_color=CARD_BG, corner_radius=12, border_width=1, border_color=BORDER_COLOR)
        self.card.pack(fill="x", pady=10)
        
        # Language Select OptionMenu
        self.lang_lbl = ctk.CTkLabel(self.card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.lang_lbl.grid(row=0, column=0, sticky="w", padx=20, pady=15)
        
        self.lang_menu = ctk.CTkOptionMenu(
            self.card,
            values=["العربية", "English"],
            fg_color=BG_COLOR,
            button_color=BTN_SECONDARY,
            button_hover_color=BTN_SECONDARY_HOVER,
            dropdown_fg_color=CARD_BG,
            dropdown_hover_color=BTN_SECONDARY_HOVER,
            dropdown_text_color=TEXT_BRIGHT,
            text_color=TEXT_BRIGHT
        )
        self.lang_menu.grid(row=0, column=1, sticky="w", padx=20, pady=15)
        
        # Set Current Language Menu Value
        current_lang = app.config.get("language", "ar")
        self.lang_menu.set("العربية" if current_lang == "ar" else "English")
        
        # Appearance Mode Selection
        self.theme_lbl = ctk.CTkLabel(self.card, text="", font=app.body_font, text_color=TEXT_MUTED)
        self.theme_lbl.grid(row=1, column=0, sticky="w", padx=20, pady=15)
        
        self.theme_menu = ctk.CTkOptionMenu(
            self.card,
            values=["Dark", "Light", "System"],
            fg_color=BG_COLOR,
            button_color=BTN_SECONDARY,
            button_hover_color=BTN_SECONDARY_HOVER,
            dropdown_fg_color=CARD_BG,
            dropdown_hover_color=BTN_SECONDARY_HOVER,
            dropdown_text_color=TEXT_BRIGHT,
            text_color=TEXT_BRIGHT
        )
        self.theme_menu.grid(row=1, column=1, sticky="w", padx=20, pady=15)
        self.theme_menu.set(app.config.get("theme", "Dark"))
        
        # Save Settings Button
        self.save_btn = ctk.CTkButton(
            self,
            text="",
            font=app.header_font,
            height=40,
            width=180,
            fg_color=ACCENT_GREEN,
            hover_color=ACCENT_GREEN_HOVER,
            text_color=("#FFFFFF", "#121212"),
            corner_radius=8,
            command=self.save_settings
        )
        self.save_btn.pack(pady=25, anchor="w")
        
        self.update_ui_texts()

    def save_settings(self):
        # Resolve language selection
        selected_lang = self.lang_menu.get()
        lang_code = "en" if "English" in selected_lang else "ar"
        self.app.config["language"] = lang_code
        
        # Resolve theme mode selection
        selected_theme = self.theme_menu.get()
        self.app.config["theme"] = selected_theme
        
        # Save config
        save_config_data(self.app.config)
        
        # Apply theme instantly
        ctk.set_appearance_mode(selected_theme)
        
        # Update the class background brush to match the new theme color
        self.app.update_class_background()
        
        # Refresh native tag colors inside console panel
        self.app.panels["console"].configure_tag_colors()
        
        # Reload option menu lists to respect new language translation
        self.lang_menu.configure(values=["العربية", "English"])
        
        # Update app-level texts
        self.app.update_ui_texts()
        self.app.show_dialog(self.app.get_txt("title"), self.app.get_txt("success_saved"), "success")

    def update_ui_texts(self):
        self.title_lbl.configure(text=self.app.get_txt("settings_title"))
        self.lang_lbl.configure(text=self.app.get_txt("language_label"))
        self.theme_lbl.configure(text=self.app.get_txt("theme_label"))
        self.save_btn.configure(text=self.app.get_txt("save_settings"))
