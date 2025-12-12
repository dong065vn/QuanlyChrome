import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import json
import subprocess
import zipfile
import time

class ChromeProfileManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Chrome Profile Manager - Quản lý Profile Chrome")
        self.root.geometry("850x700")
        self.root.resizable(False, False)

        # Đường dẫn Chrome
        self.chrome_user_data = os.path.join(os.environ['LOCALAPPDATA'], 'Google', 'Chrome', 'User Data')
        self.chrome_exe = self.find_chrome_executable()

        # Dictionary để track checkbox states
        self.selected_profiles = {}

        # Tạo giao diện
        self.create_widgets()
        self.scan_profiles()

    def create_widgets(self):
        # Frame chính
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Tiêu đề
        ttk.Label(main_frame, text="🌐 QUẢN LÝ PROFILE CHROME",
                 font=('Arial', 16, 'bold')).grid(row=0, column=0, columnspan=2, pady=10)

        # Path info
        path_frame = ttk.LabelFrame(main_frame, text="Đường dẫn Chrome User Data", padding="10")
        path_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        ttk.Label(path_frame, text=self.chrome_user_data, wraplength=800, foreground="blue").pack()

        # Profiles list
        list_frame = ttk.LabelFrame(main_frame, text="Danh sách Profiles (Click checkbox để chọn)", padding="10")
        list_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)

        # Treeview với checkbox
        columns = ('Select', 'Folder', 'Name', 'Size', 'Created')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)

        self.tree.heading('Select', text='☐ Chọn')
        self.tree.heading('Folder', text='Thư mục')
        self.tree.heading('Name', text='Tên hiển thị')
        self.tree.heading('Size', text='Kích thước')
        self.tree.heading('Created', text='Ngày tạo')

        self.tree.column('Select', width=60, anchor='center')
        self.tree.column('Folder', width=100)
        self.tree.column('Name', width=350)
        self.tree.column('Size', width=100)
        self.tree.column('Created', width=150)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Bind click để toggle checkbox
        self.tree.bind('<ButtonRelease-1>', self.toggle_checkbox)

        # Buttons
        btn_frame = ttk.Frame(main_frame, padding="10")
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="✓ Chọn tất cả", command=self.select_all, width=15).grid(row=0, column=0, padx=3)
        ttk.Button(btn_frame, text="✗ Bỏ chọn tất cả", command=self.deselect_all, width=15).grid(row=0, column=1, padx=3)
        ttk.Button(btn_frame, text="🔍 Quét lại", command=self.scan_profiles, width=15).grid(row=0, column=2, padx=3)
        ttk.Button(btn_frame, text="🚀 Mở Chrome", command=self.open_chrome, width=15).grid(row=0, column=3, padx=3)

        ttk.Button(btn_frame, text="💾 Backup Profiles đã chọn", command=self.backup_profiles, width=32).grid(row=1, column=0, columnspan=2, padx=3, pady=5)
        ttk.Button(btn_frame, text="📥 Restore Profiles", command=self.restore_profiles, width=32).grid(row=1, column=2, columnspan=2, padx=3, pady=5)

        # Info
        info_frame = ttk.LabelFrame(main_frame, text="Hướng dẫn", padding="10")
        info_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)

        info_text = """📌 Cách sử dụng:
• Click vào checkbox (☐/☑) để chọn profiles muốn backup
• Backup Profiles: Lưu các profiles đã chọn thành files ZIP riêng biệt
• Restore Profiles: Chọn files backup và chọn profiles cần restore
• Mỗi profile được backup thành 1 file ZIP riêng với tên rõ ràng

✨ TỰ ĐỘNG: Tool sẽ tự đóng Chrome khi backup, sau đó mở lại các profile đang dùng!
⚠️ LƯU Ý: Để backup 100% dữ liệu, nên chọn YES khi tool hỏi đóng Chrome."""

        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack()

        # Status bar
        self.status_var = tk.StringVar(value="Sẵn sàng")
        ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W).grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

    def is_chrome_running(self):
        """Kiểm tra Chrome đang chạy"""
        try:
            import psutil
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] and 'chrome.exe' in proc.info['name'].lower():
                    return True
            return False
        except:
            try:
                output = subprocess.check_output('tasklist', shell=True).decode()
                return 'chrome.exe' in output.lower()
            except:
                return False

    def get_running_profiles(self):
        """Phát hiện profiles nào đang mở"""
        running_profiles = []
        try:
            import psutil
            for proc in psutil.process_iter(['name', 'cmdline']):
                if proc.info['name'] and 'chrome.exe' in proc.info['name'].lower():
                    cmdline = proc.info.get('cmdline', [])
                    if cmdline:
                        for arg in cmdline:
                            if '--profile-directory=' in str(arg):
                                profile = arg.split('=')[1].strip('"').strip("'")
                                if profile not in running_profiles:
                                    running_profiles.append(profile)
        except:
            pass

        # Nếu không detect được profile cụ thể, giả định Default đang chạy
        if not running_profiles and self.is_chrome_running():
            running_profiles.append('Default')

        return running_profiles

    def close_chrome(self):
        """Đóng Chrome"""
        try:
            import psutil
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] and 'chrome.exe' in proc.info['name'].lower():
                    proc.kill()
            # Đợi Chrome đóng hoàn toàn
            time.sleep(2)
            return True
        except:
            try:
                subprocess.run('taskkill /F /IM chrome.exe', shell=True, capture_output=True)
                time.sleep(2)
                return True
            except:
                return False

    def reopen_chrome_profiles(self, profiles):
        """Mở lại các profiles đã đóng"""
        if not self.chrome_exe or not profiles:
            return

        for profile in profiles:
            try:
                subprocess.Popen([self.chrome_exe, f'--profile-directory={profile}'],
                               shell=False,
                               stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
            except:
                pass

    def find_chrome_executable(self):
        """Tìm Chrome executable"""
        paths = [
            os.path.join(os.environ.get('PROGRAMFILES', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('PROGRAMFILES(X86)', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Google', 'Chrome', 'Application', 'chrome.exe'),
        ]
        for path in paths:
            if os.path.exists(path):
                return path
        return None

    def get_profile_info(self, profile_path):
        """Đọc thông tin profile từ Preferences và Local State"""
        info = {'name': None, 'user_name': None, 'email': None}

        try:
            prefs_file = os.path.join(profile_path, 'Preferences')
            if os.path.exists(prefs_file):
                with open(prefs_file, 'r', encoding='utf-8') as f:
                    prefs = json.load(f)
                    profile_data = prefs.get('profile', {})
                    info['name'] = profile_data.get('name', '')
                    info['user_name'] = profile_data.get('user_name', '')
                    account_info = prefs.get('account_info', [])
                    if account_info:
                        info['email'] = account_info[0].get('email', '')
        except:
            pass

        try:
            local_state = os.path.join(os.path.dirname(profile_path), 'Local State')
            if os.path.exists(local_state):
                with open(local_state, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    profile_folder = os.path.basename(profile_path)
                    profile_info = data.get('profile', {}).get('info_cache', {}).get(profile_folder, {})
                    if not info['name']:
                        info['name'] = profile_info.get('name', '')
                    if not info['user_name']:
                        info['user_name'] = profile_info.get('user_name', '')
                    if not info['email']:
                        info['email'] = profile_info.get('gaia_name', '')
        except:
            pass

        return info

    def get_dir_size(self, path):
        """Tính kích thước thư mục"""
        total = 0
        try:
            for entry in os.scandir(path):
                if entry.is_file():
                    total += entry.stat().st_size
                elif entry.is_dir():
                    total += self.get_dir_size(entry.path)
        except:
            pass
        return total

    def format_size(self, size):
        """Format kích thước"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"

    def toggle_checkbox(self, event):
        """Toggle checkbox khi click"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            item = self.tree.identify_row(event.y)

            if item and column == '#1':  # Column checkbox
                current = self.selected_profiles.get(item, False)
                self.selected_profiles[item] = not current

                values = list(self.tree.item(item, 'values'))
                values[0] = '☑' if not current else '☐'
                self.tree.item(item, values=values)

    def select_all(self):
        """Chọn tất cả"""
        for item in self.selected_profiles:
            self.selected_profiles[item] = True
            values = list(self.tree.item(item, 'values'))
            values[0] = '☑'
            self.tree.item(item, values=values)

    def deselect_all(self):
        """Bỏ chọn tất cả"""
        for item in self.selected_profiles:
            self.selected_profiles[item] = False
            values = list(self.tree.item(item, 'values'))
            values[0] = '☐'
            self.tree.item(item, values=values)

    def scan_profiles(self):
        """Quét profiles"""
        self.status_var.set("Đang quét...")
        self.root.update()

        # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.selected_profiles = {}

        if not os.path.exists(self.chrome_user_data):
            messagebox.showerror("Lỗi", "Không tìm thấy Chrome User Data!")
            self.status_var.set("Lỗi: Không tìm thấy Chrome User Data")
            return

        count = 0
        try:
            for item in os.listdir(self.chrome_user_data):
                item_path = os.path.join(self.chrome_user_data, item)

                if os.path.isdir(item_path) and (item.startswith('Profile ') or item == 'Default'):
                    try:
                        size = self.get_dir_size(item_path)
                        created = datetime.fromtimestamp(os.path.getctime(item_path)).strftime('%d/%m/%Y %H:%M')

                        info = self.get_profile_info(item_path)

                        # Tạo tên hiển thị
                        parts = []
                        if info['name']:
                            parts.append(info['name'])
                        if info['user_name'] and info['user_name'] != info['name']:
                            parts.append(f"({info['user_name']})")
                        if info['email']:
                            parts.append(f"[{info['email']}]")

                        display_name = " ".join(parts) if parts else (
                            "Person 1" if item == "Default" else item
                        )

                        item_id = self.tree.insert('', tk.END, values=(
                            '☐', item, display_name, self.format_size(size), created
                        ))
                        self.selected_profiles[item_id] = False
                        count += 1
                    except Exception as e:
                        # Log lỗi nhưng tiếp tục quét
                        continue

            self.status_var.set(f"Tìm thấy {count} profiles")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi quét profiles: {str(e)}")
            self.status_var.set("Lỗi khi quét profiles")

    def create_zip_with_progress(self, source_dir, output_zip, progress_callback=None):
        """Tạo ZIP với progress"""
        files_to_backup = []
        files_backed_up = []
        files_skipped = []

        # Thu thập danh sách files
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                files_to_backup.append(os.path.join(root, file))

        # Tạo ZIP
        with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for idx, file_path in enumerate(files_to_backup, 1):
                try:
                    arcname = os.path.relpath(file_path, source_dir)
                    filename = os.path.basename(file_path)

                    # Skip locked files
                    if filename in ['LOCK', 'lockfile', 'Cookies-journal']:
                        files_skipped.append(arcname)
                        continue

                    zipf.write(file_path, arcname)
                    files_backed_up.append(arcname)

                    if progress_callback:
                        progress_callback(idx, len(files_to_backup), arcname)
                except (PermissionError, OSError) as e:
                    files_skipped.append(arcname)
                except Exception as e:
                    # Skip other errors
                    files_skipped.append(arcname)

        return files_backed_up, files_skipped

    def backup_profiles(self):
        """Backup các profiles đã chọn"""
        selected = [item_id for item_id, is_selected in self.selected_profiles.items() if is_selected]

        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất 1 profile!\n\nClick vào checkbox để chọn.")
            return

        # Kiểm tra và xử lý Chrome đang chạy
        running_profiles = []
        chrome_was_running = False

        if self.is_chrome_running():
            chrome_was_running = True
            running_profiles = self.get_running_profiles()

            response = messagebox.askyesnocancel(
                "Chrome đang chạy",
                "⚠️ Chrome đang chạy!\n\n"
                "Tool cần đóng Chrome để backup 100% dữ liệu.\n\n"
                "• YES: Đóng Chrome, backup, rồi mở lại các profile đang dùng\n"
                "• NO: Backup luôn (có thể thiếu file đang khóa)\n"
                "• CANCEL: Hủy backup\n\n"
                f"Profiles đang mở: {', '.join(running_profiles) if running_profiles else 'Default'}"
            )

            if response is None:  # Cancel
                return
            elif response:  # Yes - Đóng Chrome
                self.status_var.set("Đang đóng Chrome...")
                self.root.update()
                if not self.close_chrome():
                    messagebox.showerror("Lỗi", "Không thể đóng Chrome!")
                    return
                self.status_var.set("Chrome đã đóng")
            # else: No - Tiếp tục backup với files bị khóa

        save_folder = filedialog.askdirectory(title="Chọn thư mục lưu backups")
        if not save_folder:
            # Nếu user cancel dialog, mở lại Chrome nếu đã đóng
            if chrome_was_running and running_profiles:
                self.reopen_chrome_profiles(running_profiles)
            return

        # Progress window
        progress_win = tk.Toplevel(self.root)
        progress_win.title(f"Backup {len(selected)} Profiles")
        progress_win.geometry("600x280")
        progress_win.resizable(False, False)
        progress_win.grab_set()

        ttk.Label(progress_win, text=f"Đang backup {len(selected)} profiles...", font=('Arial', 11, 'bold')).pack(pady=10)

        profile_lbl = ttk.Label(progress_win, text="", font=('Arial', 10))
        profile_lbl.pack(pady=5)

        progress_bar = ttk.Progressbar(progress_win, length=550, mode='determinate')
        progress_bar.pack(pady=10)

        file_lbl = ttk.Label(progress_win, text="", wraplength=550)
        file_lbl.pack(pady=5)

        count_lbl = ttk.Label(progress_win, text="")
        count_lbl.pack(pady=5)

        results = []

        try:
            for idx, item_id in enumerate(selected, 1):
                values = self.tree.item(item_id, 'values')
                folder = values[1]
                name = values[2]
                profile_path = os.path.join(self.chrome_user_data, folder)

                profile_lbl.config(text=f"[{idx}/{len(selected)}] {name}")
                progress_win.update()

                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                safe_name = "".join(c for c in folder if c.isalnum() or c in (' ', '_', '-'))
                zip_name = f"Chrome_{safe_name}_{timestamp}.zip"
                zip_path = os.path.join(save_folder, zip_name)

                def update_prog(curr, total, filename):
                    progress_bar['maximum'] = total
                    progress_bar['value'] = curr
                    file_lbl.config(text=f"📄 {filename}")
                    count_lbl.config(text=f"{curr} / {total} files")
                    progress_win.update()

                file_lbl.config(text="📦 Đang nén...")
                backed_up, skipped = self.create_zip_with_progress(profile_path, zip_path, update_prog)

                # Save metadata
                metadata = {
                    'profile_folder': folder,
                    'profile_name': name,
                    'backup_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'files_backed_up': len(backed_up),
                    'files_skipped': len(skipped),
                    'file_size': os.path.getsize(zip_path)
                }

                json_path = zip_path[:-4] + '_info.json'
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)

                results.append((name, zip_name, len(backed_up), len(skipped)))

            progress_win.destroy()

            # Mở lại Chrome nếu đã đóng trước đó
            if chrome_was_running and running_profiles:
                self.status_var.set("Đang mở lại Chrome...")
                self.root.update()
                self.reopen_chrome_profiles(running_profiles)

            # Kết quả
            msg = f"✅ Backup hoàn tất {len(results)} profiles!\n\n"
            msg += f"📁 Thư mục: {save_folder}\n\n"
            for name, zip_name, backed, skipped in results:
                msg += f"• {name}\n  → {zip_name} ({backed} files"
                if skipped:
                    msg += f", {skipped} bị khóa"
                msg += ")\n"

            if chrome_was_running and running_profiles:
                msg += f"\n🔄 Chrome đã được mở lại với {len(running_profiles)} profile(s)"

            messagebox.showinfo("Thành công", msg)
            self.status_var.set(f"Backup {len(results)} profiles thành công")

        except Exception as e:
            if progress_win.winfo_exists():
                progress_win.destroy()
            # Mở lại Chrome nếu có lỗi
            if chrome_was_running and running_profiles:
                self.reopen_chrome_profiles(running_profiles)
            messagebox.showerror("Lỗi", f"Lỗi backup: {str(e)}")
            self.status_var.set("Lỗi backup")

    def restore_profiles(self):
        """Restore profiles từ backups"""
        backup_files = filedialog.askopenfilenames(
            title="Chọn các file backup (.zip)",
            filetypes=[("ZIP files", "*.zip")]
        )

        if not backup_files:
            return

        # Dialog chọn profiles cần restore
        dialog = tk.Toplevel(self.root)
        dialog.title("Chọn Profiles cần Restore")
        dialog.geometry("600x500")
        dialog.resizable(False, False)
        dialog.grab_set()

        ttk.Label(dialog, text=f"Chọn profiles cần restore ({len(backup_files)} backups)",
                 font=('Arial', 11, 'bold')).pack(pady=10)

        # Listbox với checkbox
        list_frame = ttk.Frame(dialog)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        canvas = tk.Canvas(list_frame)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        checkboxes = []

        for backup_file in backup_files:
            metadata_file = backup_file[:-4] + '_info.json'
            profile_name = os.path.basename(backup_file)

            if os.path.exists(metadata_file):
                try:
                    with open(metadata_file, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                        profile_name = metadata.get('profile_name', profile_name)
                except:
                    pass

            var = tk.BooleanVar(value=True)
            cb = ttk.Checkbutton(scrollable_frame, text=f"{profile_name}\n   📄 {os.path.basename(backup_file)}",
                                variable=var)
            cb.pack(anchor='w', pady=2)
            checkboxes.append((var, backup_file, profile_name))

        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=10)

        result = {'confirmed': False}

        def confirm():
            result['confirmed'] = True
            dialog.destroy()

        def cancel():
            dialog.destroy()

        ttk.Button(btn_frame, text="✓ Restore đã chọn", command=confirm, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✗ Hủy", command=cancel, width=20).pack(side=tk.LEFT, padx=5)

        dialog.wait_window()

        if not result['confirmed']:
            return

        # Restore
        selected_restores = [(backup_file, profile_name) for var, backup_file, profile_name in checkboxes if var.get()]

        if not selected_restores:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất 1 profile!")
            return

        results = []

        for backup_file, profile_name in selected_restores:
            try:
                # Đọc metadata để lấy tên folder gốc
                metadata_file = backup_file[:-4] + '_info.json'
                original_folder = "Default"

                if os.path.exists(metadata_file):
                    with open(metadata_file, 'r', encoding='utf-8') as f:
                        metadata = json.load(f)
                        original_folder = metadata.get('profile_folder', 'Default')

                target_path = os.path.join(self.chrome_user_data, original_folder)

                # Xác nhận ghi đè
                if os.path.exists(target_path):
                    if not messagebox.askyesno("Xác nhận",
                                              f"Profile '{original_folder}' đã tồn tại!\n\n"
                                              f"Ghi đè?\n\n"
                                              f"⚠️ Dữ liệu cũ sẽ bị xóa!"):
                        continue

                    shutil.rmtree(target_path)

                # Restore
                shutil.unpack_archive(backup_file, target_path)
                results.append((profile_name, original_folder))

            except Exception as e:
                messagebox.showerror("Lỗi", f"Lỗi restore {profile_name}:\n{str(e)}")

        if results:
            msg = f"✅ Restore thành công {len(results)} profiles!\n\n"
            for name, folder in results:
                msg += f"• {name} → {folder}\n"

            messagebox.showinfo("Thành công", msg)
            self.scan_profiles()
            self.status_var.set(f"Restore {len(results)} profiles thành công")

    def open_chrome(self):
        """Mở Chrome với profile đã chọn"""
        selected = [item for item, is_sel in self.selected_profiles.items() if is_sel]

        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất 1 profile!")
            return

        if not self.chrome_exe:
            messagebox.showerror("Lỗi", "Không tìm thấy Chrome!")
            return

        # Mở tất cả profiles đã chọn
        opened_count = 0
        failed_profiles = []

        for item_id in selected:
            try:
                values = self.tree.item(item_id, 'values')
                folder = values[1]
                name = values[2]

                subprocess.Popen([self.chrome_exe, f'--profile-directory={folder}'],
                               shell=False,
                               stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
                opened_count += 1
                time.sleep(0.5)  # Delay nhỏ giữa các lần mở
            except Exception as e:
                failed_profiles.append(name)

        # Thông báo kết quả
        if opened_count > 0:
            msg = f"✅ Đã mở {opened_count} profile(s)"
            if failed_profiles:
                msg += f"\n\n❌ Không mở được:\n" + "\n".join(f"• {p}" for p in failed_profiles)
            messagebox.showinfo("Thành công", msg)
        else:
            messagebox.showerror("Lỗi", "Không thể mở Chrome với bất kỳ profile nào!")

def main():
    root = tk.Tk()
    app = ChromeProfileManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()
