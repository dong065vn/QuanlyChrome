"""
Chrome Profile Manager v2.1
🌟 Light Theme - Giao diện sáng, chữ rõ nét, icon sinh động
"""

import os
import shutil
import json
import subprocess
import zipfile
import time
import threading
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Tuple

try:
    import customtkinter as ctk
    from CTkMessagebox import CTkMessagebox
except ImportError:
    print("⏳ Đang cài đặt thư viện...")
    import subprocess as sp
    sp.run(["pip", "install", "customtkinter", "CTkMessagebox", "pillow"], check=True)
    import customtkinter as ctk
    from CTkMessagebox import CTkMessagebox

try:
    import psutil
except ImportError:
    psutil = None

# ============== CONSTANTS ==============
APP_NAME = "Chrome Profile Manager"
APP_VERSION = "2.1"
WINDOW_SIZE = "1150x800"

# 🎨 LIGHT THEME - Màu sáng tươi, dễ nhìn
COLORS = {
    # Primary colors
    "primary": "#4F46E5",           # Indigo đậm
    "primary_hover": "#4338CA",
    "primary_light": "#E0E7FF",     # Indigo nhạt
    
    # Accent colors  
    "success": "#059669",           # Emerald
    "success_light": "#D1FAE5",
    "warning": "#D97706",           # Amber
    "warning_light": "#FEF3C7",
    "danger": "#DC2626",            # Red
    "danger_light": "#FEE2E2",
    "info": "#0284C7",              # Sky
    "info_light": "#E0F2FE",
    
    # Background & Surface
    "bg": "#F8FAFC",                # Slate 50 - nền chính
    "surface": "#FFFFFF",           # Card background
    "surface_hover": "#F1F5F9",     # Hover state
    
    # Text
    "text": "#1E293B",              # Slate 800 - chữ đậm rõ
    "text_secondary": "#64748B",    # Slate 500
    "text_muted": "#94A3B8",        # Slate 400
    
    # Border
    "border": "#E2E8F0",            # Slate 200
    "border_focus": "#4F46E5",
    
    # Avatar colors (gradient feel)
    "avatar_1": "#8B5CF6",          # Violet
    "avatar_2": "#EC4899",          # Pink
    "avatar_3": "#F59E0B",          # Amber
    "avatar_4": "#10B981",          # Emerald
    "avatar_5": "#3B82F6",          # Blue
}

# 🎯 Icon set sinh động
ICONS = {
    "app": "🌐",
    "profile": "👤",
    "folder": "📁",
    "size": "💾",
    "bookmark": "⭐",
    "extension": "🧩",
    "email": "📧",
    "calendar": "📅",
    "search": "🔍",
    "filter": "🎯",
    "select_all": "☑️",
    "deselect": "⬜",
    "refresh": "🔄",
    "chrome": "🚀",
    "backup": "💾",
    "restore": "📥",
    "cache": "🗑️",
    "success": "✅",
    "warning": "⚠️",
    "error": "❌",
    "loading": "⏳",
    "stats": "📊",
    "theme": "🌙",
    "check": "✓",
    "arrow": "→",
    "sparkle": "✨",
    "fire": "🔥",
    "rocket": "🚀",
    "shield": "🛡️",
    "clock": "🕐",
    "heart": "❤️",
}

AVATAR_COLORS = ["#8B5CF6", "#EC4899", "#F59E0B", "#10B981", "#3B82F6", "#EF4444", "#06B6D4"]


# ============== UTILITY FUNCTIONS ==============
class ChromeUtils:
    @staticmethod
    def get_chrome_user_data() -> str:
        return os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'User Data')
    
    @staticmethod
    def find_chrome_exe() -> Optional[str]:
        paths = [
            os.path.join(os.environ.get('PROGRAMFILES', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
        ]
        for path in paths:
            if os.path.exists(path):
                return path
        return None
    
    @staticmethod
    def is_chrome_running() -> bool:
        if psutil:
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] and 'chrome.exe' in proc.info['name'].lower():
                    return True
            return False
        try:
            output = subprocess.check_output('tasklist', shell=True).decode()
            return 'chrome.exe' in output.lower()
        except:
            return False
    
    @staticmethod
    def get_running_profiles() -> List[str]:
        running = []
        if psutil:
            for proc in psutil.process_iter(['name', 'cmdline']):
                if proc.info['name'] and 'chrome.exe' in proc.info['name'].lower():
                    cmdline = proc.info.get('cmdline', [])
                    if cmdline:
                        for arg in cmdline:
                            if '--profile-directory=' in str(arg):
                                profile = arg.split('=')[1].strip('"').strip("'")
                                if profile not in running:
                                    running.append(profile)
        if not running and ChromeUtils.is_chrome_running():
            running.append('Default')
        return running
    
    @staticmethod
    def close_chrome() -> bool:
        if psutil:
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] and 'chrome.exe' in proc.info['name'].lower():
                    proc.kill()
            time.sleep(2)
            return True
        try:
            subprocess.run('taskkill /F /IM chrome.exe', shell=True, capture_output=True)
            time.sleep(2)
            return True
        except:
            return False
    
    @staticmethod
    def open_profile(chrome_exe: str, profile_folder: str):
        subprocess.Popen([chrome_exe, f'--profile-directory={profile_folder}'],
            shell=False, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class ProfileAnalyzer:
    @staticmethod
    def get_profile_info(profile_path: str) -> Dict:
        info = {'name': '', 'email': '', 'avatar': ''}
        try:
            prefs_file = os.path.join(profile_path, 'Preferences')
            if os.path.exists(prefs_file):
                with open(prefs_file, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                    profile_data = prefs.get('profile', {})
                    info['name'] = profile_data.get('name', '')
                    account_info = prefs.get('account_info', [])
                    if account_info:
                        info['email'] = account_info[0].get('email', '')
        except: pass
        
        try:
            local_state = os.path.join(os.path.dirname(profile_path), 'Local State')
            if os.path.exists(local_state):
                with open(local_state, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    folder = os.path.basename(profile_path)
                    cache = data.get('profile', {}).get('info_cache', {}).get(folder, {})
                    if not info['name']: info['name'] = cache.get('name', '')
                    if not info['email']: info['email'] = cache.get('gaia_name', '')
        except: pass
        return info
    
    @staticmethod
    def get_bookmarks_count(profile_path: str) -> int:
        try:
            bookmarks_file = os.path.join(profile_path, 'Bookmarks')
            if os.path.exists(bookmarks_file):
                with open(bookmarks_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                def count_bookmarks(node):
                    count = 0
                    if node.get('type') == 'url': count = 1
                    for child in node.get('children', []): count += count_bookmarks(child)
                    return count
                total = 0
                roots = data.get('roots', {})
                for key in roots:
                    if isinstance(roots[key], dict): total += count_bookmarks(roots[key])
                return total
        except: pass
        return 0
    
    @staticmethod
    def get_extensions_count(profile_path: str) -> int:
        ext_path = os.path.join(profile_path, 'Extensions')
        if os.path.exists(ext_path):
            return len([d for d in os.listdir(ext_path) if os.path.isdir(os.path.join(ext_path, d))])
        return 0
    
    @staticmethod
    def get_cache_size(profile_path: str) -> int:
        cache_paths = ['Cache', 'Code Cache', 'GPUCache']
        total = 0
        for cache in cache_paths:
            cache_path = os.path.join(profile_path, cache)
            if os.path.exists(cache_path): total += ProfileAnalyzer.get_dir_size(cache_path)
        return total
    
    @staticmethod
    def get_dir_size(path: str) -> int:
        total = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file(): total += entry.stat().st_size
                elif entry.is_dir(): total += ProfileAnalyzer.get_dir_size(entry.path)
        except: pass
        return total
    
    @staticmethod
    def format_size(size: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0: return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"


class ProfileData:
    def __init__(self, folder: str, path: str):
        self.folder = folder
        self.path = path
        self.name = ""
        self.email = ""
        self.size = 0
        self.bookmarks = 0
        self.extensions = 0
        self.cache_size = 0
        self.created = ""
        self.selected = False
        self.color_index = hash(folder) % len(AVATAR_COLORS)
    
    def load_details(self):
        info = ProfileAnalyzer.get_profile_info(self.path)
        self.name = info['name'] or ("Person 1" if self.folder == "Default" else self.folder)
        self.email = info['email']
        self.size = ProfileAnalyzer.get_dir_size(self.path)
        self.bookmarks = ProfileAnalyzer.get_bookmarks_count(self.path)
        self.extensions = ProfileAnalyzer.get_extensions_count(self.path)
        self.cache_size = ProfileAnalyzer.get_cache_size(self.path)
        try: self.created = datetime.fromtimestamp(os.path.getctime(self.path)).strftime('%d/%m/%Y')
        except: self.created = "N/A"


# ============== UI COMPONENTS ==============
class ProfileCard(ctk.CTkFrame):
    """Card hiển thị profile - Light theme với shadow effect"""
    
    def __init__(self, master, profile: ProfileData, on_select_callback=None, **kwargs):
        super().__init__(master, corner_radius=16, fg_color=COLORS["surface"], 
                        border_width=2, border_color=COLORS["border"], **kwargs)
        self.profile = profile
        self.on_select = on_select_callback
        self.is_selected = False
        self.avatar_color = AVATAR_COLORS[profile.color_index]
        self.setup_ui()
        self.bind("<Button-1>", self.toggle_select)
        self.bind("<Enter>", self.on_hover_enter)
        self.bind("<Leave>", self.on_hover_leave)
    
    def setup_ui(self):
        # Main container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=15, pady=12)
        container.bind("<Button-1>", self.toggle_select)
        
        # Left: Checkbox + Avatar
        left_frame = ctk.CTkFrame(container, fg_color="transparent")
        left_frame.pack(side="left", padx=(0, 15))
        left_frame.bind("<Button-1>", self.toggle_select)
        
        self.checkbox = ctk.CTkCheckBox(
            left_frame, text="", width=22, height=22,
            command=self.on_checkbox_click,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            border_color=COLORS["border"], checkmark_color="white"
        )
        self.checkbox.pack(side="left", padx=(0, 12))
        
        # Avatar với màu gradient
        avatar_frame = ctk.CTkFrame(left_frame, width=52, height=52, corner_radius=26, fg_color=self.avatar_color)
        avatar_frame.pack(side="left")
        avatar_frame.pack_propagate(False)
        avatar_frame.bind("<Button-1>", self.toggle_select)
        
        initial = self.profile.name[0].upper() if self.profile.name else "?"
        ctk.CTkLabel(avatar_frame, text=initial, font=("Segoe UI", 22, "bold"), 
                    text_color="white").place(relx=0.5, rely=0.5, anchor="center")
        
        # Center: Info
        info_frame = ctk.CTkFrame(container, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True)
        info_frame.bind("<Button-1>", self.toggle_select)
        
        # Name row
        name_row = ctk.CTkFrame(info_frame, fg_color="transparent")
        name_row.pack(anchor="w", fill="x")
        name_row.bind("<Button-1>", self.toggle_select)
        
        ctk.CTkLabel(name_row, text=self.profile.name, font=("Segoe UI Semibold", 15), 
                    text_color=COLORS["text"]).pack(side="left")
        
        if self.profile.email:
            ctk.CTkLabel(name_row, text=f"  {ICONS['email']} {self.profile.email}", 
                        font=("Segoe UI", 11), text_color=COLORS["text_secondary"]).pack(side="left", padx=(8, 0))
        
        # Stats row với icons sinh động
        stats_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        stats_frame.pack(anchor="w", pady=(6, 0))
        stats_frame.bind("<Button-1>", self.toggle_select)
        
        stats = [
            (ICONS["folder"], self.profile.folder, COLORS["info"]),
            (ICONS["size"], ProfileAnalyzer.format_size(self.profile.size), COLORS["success"]),
            (ICONS["bookmark"], str(self.profile.bookmarks), COLORS["warning"]),
            (ICONS["extension"], str(self.profile.extensions), COLORS["avatar_1"]),
        ]
        
        for icon, value, color in stats:
            stat_label = ctk.CTkLabel(stats_frame, text=f"{icon} {value}", 
                                     font=("Segoe UI", 11), text_color=COLORS["text_secondary"])
            stat_label.pack(side="left", padx=(0, 16))
            stat_label.bind("<Button-1>", self.toggle_select)
        
        # Right: Date
        date_frame = ctk.CTkFrame(container, fg_color="transparent")
        date_frame.pack(side="right", padx=(15, 0))
        date_frame.bind("<Button-1>", self.toggle_select)
        
        ctk.CTkLabel(date_frame, text=f"{ICONS['calendar']} {self.profile.created}", 
                    font=("Segoe UI", 10), text_color=COLORS["text_muted"]).pack()
    
    def on_hover_enter(self, event):
        if not self.is_selected:
            self.configure(fg_color=COLORS["surface_hover"], border_color=COLORS["primary"])
    
    def on_hover_leave(self, event):
        if not self.is_selected:
            self.configure(fg_color=COLORS["surface"], border_color=COLORS["border"])
    
    def toggle_select(self, event=None):
        self.is_selected = not self.is_selected
        self.profile.selected = self.is_selected
        self.checkbox.select() if self.is_selected else self.checkbox.deselect()
        self.update_style()
        if self.on_select: self.on_select(self.profile)
    
    def on_checkbox_click(self):
        self.is_selected = self.checkbox.get()
        self.profile.selected = self.is_selected
        self.update_style()
        if self.on_select: self.on_select(self.profile)
    
    def update_style(self):
        if self.is_selected:
            self.configure(fg_color=COLORS["primary_light"], border_color=COLORS["primary"])
        else:
            self.configure(fg_color=COLORS["surface"], border_color=COLORS["border"])
    
    def set_selected(self, selected: bool):
        self.is_selected = selected
        self.profile.selected = selected
        self.checkbox.select() if selected else self.checkbox.deselect()
        self.update_style()


class SearchBar(ctk.CTkFrame):
    """Search bar với style sáng"""
    
    def __init__(self, master, on_search_callback=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.on_search = on_search_callback
        self.setup_ui()
    
    def setup_ui(self):
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", self.on_search_change)
        
        self.search_entry = ctk.CTkEntry(
            self, placeholder_text=f"{ICONS['search']} Tìm kiếm profile...",
            textvariable=self.search_var, width=280, height=42, corner_radius=21,
            font=("Segoe UI", 12), fg_color=COLORS["surface"],
            border_color=COLORS["border"], text_color=COLORS["text"],
            placeholder_text_color=COLORS["text_muted"]
        )
        self.search_entry.pack(side="left", padx=(0, 12))
        
        self.filter_var = ctk.StringVar(value="Tất cả")
        self.filter_menu = ctk.CTkOptionMenu(
            self, values=[f"{ICONS['filter']} Tất cả", f"{ICONS['email']} Có email", 
                         "⬜ Không email", f"{ICONS['fire']} Size > 100MB"],
            variable=self.filter_var, command=self.on_filter_change,
            width=160, height=42, corner_radius=21, font=("Segoe UI", 12),
            fg_color=COLORS["surface"], button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"], text_color=COLORS["text"],
            dropdown_fg_color=COLORS["surface"], dropdown_text_color=COLORS["text"],
            dropdown_hover_color=COLORS["primary_light"]
        )
        self.filter_menu.pack(side="left")
    
    def on_search_change(self, *args):
        if self.on_search: self.on_search(self.search_var.get(), self.filter_var.get())
    
    def on_filter_change(self, value):
        if self.on_search: self.on_search(self.search_var.get(), value)


class StatsPanel(ctk.CTkFrame):
    """Panel thống kê với cards riêng biệt"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, corner_radius=16, fg_color=COLORS["surface"], 
                        border_width=1, border_color=COLORS["border"], **kwargs)
        self.setup_ui()
    
    def setup_ui(self):
        self.stats_labels = {}
        stats = [
            ("total", ICONS["stats"], "Tổng profiles", "0", COLORS["primary"]),
            ("selected", ICONS["success"], "Đã chọn", "0", COLORS["success"]),
            ("total_size", ICONS["size"], "Dung lượng", "0 MB", COLORS["info"]),
            ("bookmarks", ICONS["bookmark"], "Bookmarks", "0", COLORS["warning"]),
        ]
        
        for i, (key, icon, label, value, color) in enumerate(stats):
            frame = ctk.CTkFrame(self, fg_color="transparent")
            frame.pack(side="left", expand=True, fill="both", padx=20, pady=15)
            
            # Icon + Label
            header = ctk.CTkFrame(frame, fg_color="transparent")
            header.pack()
            ctk.CTkLabel(header, text=f"{icon} {label}", font=("Segoe UI", 11), 
                        text_color=COLORS["text_secondary"]).pack()
            
            # Value
            self.stats_labels[key] = ctk.CTkLabel(frame, text=value, 
                font=("Segoe UI Bold", 20), text_color=color)
            self.stats_labels[key].pack(pady=(4, 0))
    
    def update_stats(self, profiles: List[ProfileData]):
        selected = [p for p in profiles if p.selected]
        total_size = sum(p.size for p in profiles)
        total_bookmarks = sum(p.bookmarks for p in profiles)
        
        self.stats_labels["total"].configure(text=str(len(profiles)))
        self.stats_labels["selected"].configure(text=str(len(selected)))
        self.stats_labels["total_size"].configure(text=ProfileAnalyzer.format_size(total_size))
        self.stats_labels["bookmarks"].configure(text=str(total_bookmarks))


# ============== MAIN APPLICATION ==============
class ChromeProfileManager(ctk.CTk):
    """Main app - Light Theme"""
    
    def __init__(self):
        super().__init__()
        
        self.title(f"{ICONS['app']} {APP_NAME} v{APP_VERSION}")
        self.geometry(WINDOW_SIZE)
        self.minsize(950, 650)
        
        # 🌟 Set Light Theme
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color=COLORS["bg"])
        
        # Data
        self.chrome_user_data = ChromeUtils.get_chrome_user_data()
        self.chrome_exe = ChromeUtils.find_chrome_exe()
        self.profiles: List[ProfileData] = []
        self.profile_cards: List[ProfileCard] = []
        
        self.setup_ui()
        self.after(100, self.scan_profiles)
    
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        self.create_header()
        
        self.stats_panel = StatsPanel(self)
        self.stats_panel.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        
        self.create_main_content()
        self.create_footer()
    
    def create_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 16))
        header.grid_columnconfigure(1, weight=1)
        
        # Title với icon sinh động
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="w")
        
        ctk.CTkLabel(title_frame, text=f"{ICONS['app']} Chrome Profile Manager", 
                    font=("Segoe UI Bold", 26), text_color=COLORS["text"]).pack(side="left")
        
        version_badge = ctk.CTkFrame(title_frame, fg_color=COLORS["primary_light"], corner_radius=12)
        version_badge.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(version_badge, text=f" {ICONS['sparkle']} v{APP_VERSION} ", 
                    font=("Segoe UI", 11), text_color=COLORS["primary"]).pack(padx=8, pady=4)
        
        # Search bar
        self.search_bar = SearchBar(header, on_search_callback=self.filter_profiles)
        self.search_bar.grid(row=0, column=1, sticky="e")
    
    def create_main_content(self):
        self.scroll_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=COLORS["primary"],
            scrollbar_button_hover_color=COLORS["primary_hover"]
        )
        self.scroll_frame.grid(row=2, column=0, sticky="nsew", padx=24, pady=8)
        self.scroll_frame.grid_columnconfigure(0, weight=1)
        
        self.loading_label = ctk.CTkLabel(
            self.scroll_frame, text=f"{ICONS['loading']} Đang quét profiles...",
            font=("Segoe UI", 15), text_color=COLORS["text_secondary"]
        )
        self.loading_label.grid(row=0, column=0, pady=60)
    
    def create_footer(self):
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew", padx=24, pady=(12, 20))
        
        # Left buttons
        left_frame = ctk.CTkFrame(footer, fg_color="transparent")
        left_frame.pack(side="left")
        
        btn_style = {"height": 42, "corner_radius": 21, "font": ("Segoe UI Semibold", 12)}
        
        ctk.CTkButton(left_frame, text=f"{ICONS['select_all']} Chọn tất cả", width=130,
            command=self.select_all, fg_color=COLORS["surface"], text_color=COLORS["text"],
            border_width=1, border_color=COLORS["border"], hover_color=COLORS["surface_hover"], **btn_style
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(left_frame, text=f"{ICONS['deselect']} Bỏ chọn", width=120,
            command=self.deselect_all, fg_color=COLORS["surface"], text_color=COLORS["text"],
            border_width=1, border_color=COLORS["border"], hover_color=COLORS["surface_hover"], **btn_style
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(left_frame, text=f"{ICONS['refresh']} Quét lại", width=120,
            command=self.scan_profiles, fg_color=COLORS["surface"], text_color=COLORS["text"],
            border_width=1, border_color=COLORS["border"], hover_color=COLORS["surface_hover"], **btn_style
        ).pack(side="left")
        
        # Right buttons - Main actions với màu sắc
        right_frame = ctk.CTkFrame(footer, fg_color="transparent")
        right_frame.pack(side="right")
        
        ctk.CTkButton(right_frame, text=f"{ICONS['cache']} Xóa Cache", width=135,
            command=self.clear_cache, fg_color=COLORS["warning"], 
            hover_color="#B45309", text_color="white", **btn_style
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(right_frame, text=f"{ICONS['chrome']} Mở Chrome", width=140,
            command=self.open_chrome, fg_color=COLORS["info"], 
            hover_color="#0369A1", text_color="white", **btn_style
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(right_frame, text=f"{ICONS['restore']} Restore", width=130,
            command=self.restore_profiles, fg_color=COLORS["success"], 
            hover_color="#047857", text_color="white", **btn_style
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(right_frame, text=f"{ICONS['backup']} Backup", width=130,
            command=self.backup_profiles, fg_color=COLORS["primary"], 
            hover_color=COLORS["primary_hover"], text_color="white", **btn_style
        ).pack(side="left")
        
        # Status bar
        self.status_var = ctk.StringVar(value=f"{ICONS['success']} Sẵn sàng")
        self.status_label = ctk.CTkLabel(self, textvariable=self.status_var,
            font=("Segoe UI", 11), text_color=COLORS["text_secondary"])
        self.status_label.grid(row=4, column=0, sticky="w", padx=24, pady=(0, 12))
    
    def scan_profiles(self):
        self.status_var.set(f"{ICONS['loading']} Đang quét profiles...")
        self.loading_label.grid(row=0, column=0, pady=60)
        
        for card in self.profile_cards: card.destroy()
        self.profile_cards.clear()
        self.profiles.clear()
        
        def scan_thread():
            profiles = []
            if os.path.exists(self.chrome_user_data):
                for item in os.listdir(self.chrome_user_data):
                    item_path = os.path.join(self.chrome_user_data, item)
                    if os.path.isdir(item_path) and (item.startswith('Profile ') or item == 'Default'):
                        profile = ProfileData(item, item_path)
                        profile.load_details()
                        profiles.append(profile)
            profiles.sort(key=lambda p: p.name.lower())
            self.after(0, lambda: self.display_profiles(profiles))
        
        threading.Thread(target=scan_thread, daemon=True).start()
    
    def display_profiles(self, profiles: List[ProfileData]):
        self.profiles = profiles
        self.loading_label.grid_forget()
        
        for i, profile in enumerate(profiles):
            card = ProfileCard(self.scroll_frame, profile, on_select_callback=self.on_profile_select)
            card.grid(row=i, column=0, sticky="ew", pady=6)
            self.profile_cards.append(card)
        
        self.stats_panel.update_stats(profiles)
        self.status_var.set(f"{ICONS['success']} Tìm thấy {len(profiles)} profiles")
    
    def filter_profiles(self, search_text: str, filter_type: str):
        search_lower = search_text.lower()
        for card in self.profile_cards:
            profile = card.profile
            visible = True
            if search_text:
                visible = (search_lower in profile.name.lower() or 
                          search_lower in profile.email.lower() or
                          search_lower in profile.folder.lower())
            if visible and "Tất cả" not in filter_type:
                if "email" in filter_type.lower():
                    if "Có" in filter_type: visible = bool(profile.email)
                    else: visible = not profile.email
                elif "100MB" in filter_type:
                    visible = profile.size > 100 * 1024 * 1024
            card.grid() if visible else card.grid_remove()
    
    def on_profile_select(self, profile: ProfileData):
        self.stats_panel.update_stats(self.profiles)
    
    def select_all(self):
        for card in self.profile_cards:
            if card.winfo_ismapped(): card.set_selected(True)
        self.stats_panel.update_stats(self.profiles)
    
    def deselect_all(self):
        for card in self.profile_cards: card.set_selected(False)
        self.stats_panel.update_stats(self.profiles)
    
    def get_selected_profiles(self) -> List[ProfileData]:
        return [p for p in self.profiles if p.selected]
    
    def show_message(self, title: str, message: str, icon: str = "info"):
        CTkMessagebox(title=title, message=message, icon=icon)
    
    def show_confirm(self, title: str, message: str) -> bool:
        msg = CTkMessagebox(title=title, message=message, icon="question", option_1="Có", option_2="Không")
        return msg.get() == "Có"
    
    def show_yesnocancel(self, title: str, message: str) -> Optional[bool]:
        msg = CTkMessagebox(title=title, message=message, icon="question", 
                           option_1="Có", option_2="Không", option_3="Hủy")
        result = msg.get()
        if result == "Có": return True
        elif result == "Không": return False
        return None


    def open_chrome(self):
        selected = self.get_selected_profiles()
        if not selected:
            self.show_message(f"{ICONS['warning']} Thông báo", "Vui lòng chọn ít nhất 1 profile!", "warning")
            return
        if not self.chrome_exe:
            self.show_message(f"{ICONS['error']} Lỗi", "Không tìm thấy Chrome!", "cancel")
            return
        for profile in selected:
            ChromeUtils.open_profile(self.chrome_exe, profile.folder)
            time.sleep(0.3)
        self.show_message(f"{ICONS['success']} Thành công", f"Đã mở {len(selected)} profile(s) {ICONS['rocket']}", "check")
    
    def clear_cache(self):
        selected = self.get_selected_profiles()
        if not selected:
            self.show_message(f"{ICONS['warning']} Thông báo", "Vui lòng chọn ít nhất 1 profile!", "warning")
            return
        
        total_cache = sum(p.cache_size for p in selected)
        if not self.show_confirm(f"{ICONS['cache']} Xác nhận xóa cache",
            f"Xóa cache của {len(selected)} profile(s)?\n\n"
            f"{ICONS['size']} Dung lượng giải phóng: {ProfileAnalyzer.format_size(total_cache)}\n\n"
            f"{ICONS['warning']} Chrome cần được đóng trước khi xóa!"):
            return
        
        if ChromeUtils.is_chrome_running():
            response = self.show_yesnocancel(f"{ICONS['chrome']} Chrome đang chạy",
                "Cần đóng Chrome để xóa cache.\n\nĐóng Chrome?")
            if response is None: return
            if response: ChromeUtils.close_chrome()
            else:
                self.show_message(f"{ICONS['warning']} Thông báo", "Không thể xóa cache khi Chrome đang chạy", "warning")
                return
        
        for profile in selected:
            for cache in ['Cache', 'Code Cache', 'GPUCache', 'Service Worker']:
                cache_path = os.path.join(profile.path, cache)
                if os.path.exists(cache_path):
                    try: shutil.rmtree(cache_path)
                    except: pass
        
        self.show_message(f"{ICONS['success']} Thành công", 
            f"Đã xóa cache! {ICONS['sparkle']}\nGiải phóng: {ProfileAnalyzer.format_size(total_cache)}", "check")
        self.scan_profiles()
    
    def backup_profiles(self):
        selected = self.get_selected_profiles()
        if not selected:
            self.show_message(f"{ICONS['warning']} Thông báo", "Vui lòng chọn ít nhất 1 profile!", "warning")
            return
        
        running_profiles = []
        chrome_was_running = False
        
        if ChromeUtils.is_chrome_running():
            chrome_was_running = True
            running_profiles = ChromeUtils.get_running_profiles()
            response = self.show_yesnocancel(f"{ICONS['chrome']} Chrome đang chạy",
                f"{ICONS['warning']} Chrome đang chạy!\n\n"
                "Tool cần đóng Chrome để backup 100% dữ liệu.\n\n"
                f"{ICONS['check']} Có: Đóng Chrome, backup, rồi mở lại\n"
                f"{ICONS['arrow']} Không: Backup luôn (có thể thiếu file)\n"
                f"{ICONS['error']} Hủy: Không backup")
            if response is None: return
            if response:
                self.status_var.set(f"{ICONS['loading']} Đang đóng Chrome...")
                self.update()
                ChromeUtils.close_chrome()
        
        from tkinter import filedialog
        save_folder = filedialog.askdirectory(title="Chọn thư mục lưu backup")
        if not save_folder:
            if chrome_was_running and running_profiles:
                for p in running_profiles: ChromeUtils.open_profile(self.chrome_exe, p)
            return
        
        # Progress window
        progress_win = ctk.CTkToplevel(self)
        progress_win.title(f"{ICONS['backup']} Đang backup...")
        progress_win.geometry("520x220")
        progress_win.resizable(False, False)
        progress_win.grab_set()
        progress_win.transient(self)
        progress_win.configure(fg_color=COLORS["bg"])
        
        progress_win.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 520) // 2
        y = self.winfo_y() + (self.winfo_height() - 220) // 2
        progress_win.geometry(f"+{x}+{y}")
        
        progress_label = ctk.CTkLabel(progress_win, text=f"{ICONS['loading']} Đang chuẩn bị...", 
            font=("Segoe UI Semibold", 15), text_color=COLORS["text"])
        progress_label.pack(pady=(25, 15))
        
        progress_bar = ctk.CTkProgressBar(progress_win, width=450, height=12, corner_radius=6,
            fg_color=COLORS["border"], progress_color=COLORS["primary"])
        progress_bar.pack(pady=10)
        progress_bar.set(0)
        
        file_label = ctk.CTkLabel(progress_win, text="", font=("Segoe UI", 11), 
            text_color=COLORS["text_secondary"])
        file_label.pack(pady=10)
        
        results = []
        
        def update_progress(label_text=None, bar_value=None, file_text=None):
            """Thread-safe UI update"""
            try:
                if label_text and progress_win.winfo_exists():
                    progress_label.configure(text=label_text)
                if bar_value is not None and progress_win.winfo_exists():
                    progress_bar.set(bar_value)
                if file_text and progress_win.winfo_exists():
                    file_label.configure(text=file_text)
            except: pass
        
        def backup_thread():
            nonlocal results
            for idx, profile in enumerate(selected):
                # Update UI từ main thread
                self.after(0, lambda i=idx, p=profile: update_progress(
                    f"{ICONS['backup']} [{i+1}/{len(selected)}] {p.name}", i / len(selected)))
                
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                safe_name = "".join(c for c in profile.folder if c.isalnum() or c in (' ', '_', '-'))
                zip_name = f"Chrome_{safe_name}_{timestamp}.zip"
                zip_path = os.path.join(save_folder, zip_name)
                
                backed_up, skipped = 0, 0
                try:
                    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for root, dirs, files in os.walk(profile.path):
                            for file in files:
                                file_path = os.path.join(root, file)
                                arcname = os.path.relpath(file_path, profile.path)
                                if file in ['LOCK', 'lockfile', 'Cookies-journal']:
                                    skipped += 1
                                    continue
                                try:
                                    zipf.write(file_path, arcname)
                                    backed_up += 1
                                    # Update file label mỗi 50 files
                                    if backed_up % 50 == 0:
                                        self.after(0, lambda a=arcname: update_progress(file_text=f"{ICONS['folder']} {a[:55]}..."))
                                except: skipped += 1
                    
                    metadata = {
                        'profile_folder': profile.folder, 'profile_name': profile.name,
                        'backup_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'files_backed_up': backed_up, 'files_skipped': skipped
                    }
                    with open(zip_path[:-4] + '_info.json', 'w', encoding='utf-8') as f:
                        json.dump(metadata, f, indent=2, ensure_ascii=False)
                    results.append((profile.name, zip_name, backed_up, skipped))
                except Exception as e:
                    results.append((profile.name, f"LỖI: {str(e)}", 0, 0))
            
            self.after(0, lambda: update_progress(bar_value=1))
            self.after(500, finish_backup)
        
        def finish_backup():
            progress_win.destroy()
            if chrome_was_running and running_profiles:
                for p in running_profiles: ChromeUtils.open_profile(self.chrome_exe, p)
            
            msg = f"{ICONS['success']} Backup hoàn tất!\n\n{ICONS['folder']} {save_folder}\n\n"
            for name, zip_name, backed, skipped in results:
                if backed > 0:
                    msg += f"{ICONS['check']} {name}: {backed} files"
                    if skipped: msg += f" ({skipped} bỏ qua)"
                    msg += "\n"
                else: msg += f"{ICONS['error']} {name}: {zip_name}\n"
            
            self.show_message(f"{ICONS['success']} Backup hoàn tất", msg, "check")
            self.status_var.set(f"{ICONS['success']} Backup {len(results)} profiles thành công")
        
        threading.Thread(target=backup_thread, daemon=True).start()
    
    def restore_profiles(self):
        from tkinter import filedialog
        backup_files = filedialog.askopenfilenames(title="Chọn file backup (.zip)", filetypes=[("ZIP files", "*.zip")])
        if not backup_files: return
        
        profiles_info = []
        for backup_file in backup_files:
            metadata_file = backup_file[:-4] + '_info.json'
            profile_name = os.path.basename(backup_file)
            folder = "Default"
            if os.path.exists(metadata_file):
                try:
                    with open(metadata_file, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                        profile_name = metadata.get('profile_name', profile_name)
                        folder = metadata.get('profile_folder', 'Default')
                except: pass
            profiles_info.append((backup_file, profile_name, folder))
        
        msg = f"Restore {len(profiles_info)} profile(s)?\n\n"
        for _, name, folder in profiles_info:
            msg += f"{ICONS['arrow']} {name} → {folder}\n"
        msg += f"\n{ICONS['warning']} Dữ liệu cũ sẽ bị ghi đè!"
        
        if not self.show_confirm(f"{ICONS['restore']} Xác nhận Restore", msg): return
        
        # Phải đóng Chrome trước khi restore
        if ChromeUtils.is_chrome_running():
            if self.show_confirm(f"{ICONS['chrome']} Chrome đang chạy", 
                "⚠️ BẮT BUỘC phải đóng Chrome để restore.\n\nĐóng Chrome ngay?"):
                self.status_var.set(f"{ICONS['loading']} Đang đóng Chrome...")
                self.update()
                ChromeUtils.close_chrome()
                time.sleep(1)  # Đợi Chrome đóng hoàn toàn
            else: 
                self.show_message(f"{ICONS['warning']} Thông báo", 
                    "Không thể restore khi Chrome đang chạy!", "warning")
                return
        
        # Progress window cho restore
        progress_win = ctk.CTkToplevel(self)
        progress_win.title(f"{ICONS['restore']} Đang restore...")
        progress_win.geometry("480x180")
        progress_win.resizable(False, False)
        progress_win.grab_set()
        progress_win.transient(self)
        progress_win.configure(fg_color=COLORS["bg"])
        
        progress_win.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 480) // 2
        y = self.winfo_y() + (self.winfo_height() - 180) // 2
        progress_win.geometry(f"+{x}+{y}")
        
        progress_label = ctk.CTkLabel(progress_win, text=f"{ICONS['loading']} Đang restore...", 
            font=("Segoe UI Semibold", 14), text_color=COLORS["text"])
        progress_label.pack(pady=(25, 15))
        
        progress_bar = ctk.CTkProgressBar(progress_win, width=400, height=10, corner_radius=5,
            fg_color=COLORS["border"], progress_color=COLORS["success"])
        progress_bar.pack(pady=10)
        progress_bar.set(0)
        
        success = []
        errors = []
        
        def do_restore():
            for idx, (backup_file, profile_name, folder) in enumerate(profiles_info):
                try:
                    progress_label.configure(text=f"{ICONS['restore']} [{idx+1}/{len(profiles_info)}] {profile_name}")
                    progress_bar.set((idx + 0.5) / len(profiles_info))
                    progress_win.update()
                except: pass
                
                target_path = os.path.join(self.chrome_user_data, folder)
                try:
                    # Xóa folder cũ với retry
                    if os.path.exists(target_path):
                        for attempt in range(3):
                            try:
                                shutil.rmtree(target_path)
                                break
                            except PermissionError:
                                time.sleep(0.5)
                        else:
                            # Nếu không xóa được, tạo folder mới với tên khác
                            target_path = os.path.join(self.chrome_user_data, f"{folder}_restored")
                    
                    # Extract zip
                    with zipfile.ZipFile(backup_file, 'r') as zipf:
                        zipf.extractall(target_path)
                    
                    success.append(profile_name)
                except Exception as e:
                    errors.append((profile_name, str(e)))
                
                try:
                    progress_bar.set((idx + 1) / len(profiles_info))
                    progress_win.update()
                except: pass
            
            # Đóng progress và hiện kết quả
            try: progress_win.destroy()
            except: pass
            
            if success:
                msg = f"Restore thành công {len(success)} profile(s)! {ICONS['sparkle']}\n\n"
                for name in success:
                    msg += f"{ICONS['check']} {name}\n"
                if errors:
                    msg += f"\n{ICONS['warning']} Lỗi:\n"
                    for name, err in errors:
                        msg += f"{ICONS['error']} {name}: {err[:50]}\n"
                self.show_message(f"{ICONS['success']} Restore hoàn tất", msg, "check")
                self.scan_profiles()
            elif errors:
                msg = "Không restore được profile nào!\n\n"
                for name, err in errors:
                    msg += f"{ICONS['error']} {name}: {err}\n"
                self.show_message(f"{ICONS['error']} Lỗi", msg, "cancel")
        
        # Chạy restore sau khi UI hiển thị
        self.after(100, do_restore)


# ============== ENTRY POINT ==============
def main():
    app = ChromeProfileManager()
    app.mainloop()

if __name__ == "__main__":
    main()
