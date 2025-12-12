# Chrome Profile Manager - Quản lý Profile Chrome

**Phiên bản: 1.1 (Đã tối ưu)**

Tool đơn giản để backup và restore toàn bộ profile Chrome, giúp bạn dễ dàng khôi phục lại tất cả dữ liệu khi cài lại Windows.

## Tính năng

- ✅ Quét và hiển thị tất cả profiles Chrome (cả tên thư mục và tên hiển thị)
- ✅ **Mở nhiều Chrome profiles cùng lúc**
- ✅ **Backup nhiều profiles cùng một lúc**
- ✅ **Tự động đóng và mở lại Chrome khi backup**
- ✅ Backup profile thành file ZIP riêng biệt cho từng profile
- ✅ Restore nhiều profiles từ file backup
- ✅ Hiển thị kích thước và ngày tạo của mỗi profile
- ✅ Lưu metadata kèm theo backup
- ✅ Giao diện đơn giản, dễ sử dụng
- ✅ Hiển thị tiến trình backup real-time

## Yêu cầu hệ thống

- **Windows 7/8/10/11**
- **Python 3.7 trở lên** (download tại [python.org](https://www.python.org/downloads/))
- **Thư viện cần thiết:**
  - `tkinter` (có sẵn với Python)
  - `psutil` (cài đặt: `pip install psutil`)

## Cách cài đặt Python (nếu chưa có)

1. Truy cập [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Download Python phiên bản mới nhất (3.7 trở lên)
3. Chạy file cài đặt
4. **QUAN TRỌNG**: Tick vào ô "Add Python to PATH" trước khi nhấn Install
5. Nhấn "Install Now" và đợi hoàn tất

## Cách sử dụng

### Bước 1: Chạy tool

Có 2 cách:

**Cách 1: Double-click vào file** (dễ nhất)
- Double-click vào file `chrome_profile_manager.py`
- Nếu không mở được, click chuột phải → "Open with" → chọn Python

**Cách 2: Dùng Command Prompt**
```bash
cd c:\Project\QuanlyChrome
python chrome_profile_manager.py
```

### Bước 2: Backup Profiles

1. Mở tool, danh sách profiles sẽ tự động hiển thị
2. **Click vào checkbox (☐)** để chọn profiles muốn backup
   - Có thể chọn nhiều profiles cùng lúc
   - Dùng "✓ Chọn tất cả" để chọn tất cả
3. Nhấn nút "💾 Backup Profiles đã chọn"
4. Nếu Chrome đang chạy, tool sẽ hỏi:
   - **YES**: Tự động đóng Chrome, backup, rồi mở lại
   - **NO**: Backup luôn (có thể thiếu file đang khóa)
   - **CANCEL**: Hủy backup
5. Chọn thư mục lưu backups (khuyến nghị: USB, ổ D, hoặc OneDrive)
6. Đợi quá trình backup hoàn tất

**Tool sẽ tự động:**
- Đóng Chrome nếu cần
- Nén từng profile thành file ZIP riêng
- Hiển thị tiến trình backup real-time
- Lưu metadata kèm theo
- Mở lại Chrome với các profiles đang dùng

**File backup cho mỗi profile:**
- File `Chrome_ProfileName_20251129_143000.zip` - Backup data
- File `Chrome_ProfileName_20251129_143000_info.json` - Metadata

### Bước 3: Restore Profiles (sau khi cài lại Windows)

1. Cài đặt Python và psutil (nếu máy mới)
2. Copy tool và file backup về máy
3. **Đóng hoàn toàn Chrome**
4. Mở tool
5. Nhấn nút "📥 Restore Profiles"
6. Chọn file(s) backup (.zip) - có thể chọn nhiều files
7. Chọn profiles muốn restore (tool hiển thị danh sách)
8. Click "✓ Restore đã chọn"
9. Xác nhận ghi đè nếu profile đã tồn tại
10. Đợi quá trình restore hoàn tất
11. Mở Chrome và kiểm tra - **tất cả dữ liệu sẽ y hệt như cũ!**

**Tool sẽ tự động:**
- Đọc metadata từ file _info.json
- Hiển thị thông tin backup (tên, ngày, số files)
- Giải nén dữ liệu vào đúng vị trí
- Xác nhận kết quả restore

## Profile Chrome chứa những gì?

Khi backup profile Chrome, bạn sẽ lưu được:

- ✅ Tất cả bookmark (dấu trang)
- ✅ Lịch sử duyệt web
- ✅ Mật khẩu đã lưu
- ✅ Extensions (tiện ích mở rộng)
- ✅ Cookies và phiên đăng nhập
- ✅ Cài đặt và tùy chỉnh
- ✅ Dữ liệu ứng dụng web
- ✅ Autofill (tự động điền form)

## Các lưu ý quan trọng

### ⚠️ Phải đóng Chrome trước khi Backup/Restore

Chrome khóa file khi đang chạy, nên phải đóng hoàn toàn:
- Thoát Chrome (không chỉ đóng cửa sổ)
- Kiểm tra Task Manager, đảm bảo không còn process "chrome.exe"

### 💾 Lưu file backup ở đâu?

**Khuyến nghị:**
- USB/Ổ cứng ngoài
- Ổ D (nếu khác ổ Windows)
- Cloud storage (OneDrive, Google Drive, Dropbox)
- **KHÔNG nên**: Lưu ở ổ C (sẽ mất khi format)

### 📂 Vị trí Profile Chrome

Tool tự động tìm profile tại:
```
C:\Users\[TÊN_USER]\AppData\Local\Google\Chrome\User Data
```

## Xử lý lỗi thường gặp

### Lỗi: "Không tìm thấy thư mục Chrome User Data"

**Nguyên nhân**: Chưa cài Chrome hoặc cài ở vị trí khác

**Giải pháp**:
- Cài Chrome
- Hoặc kiểm tra xem Chrome có cài đúng không

### Lỗi: "Không thể backup/restore"

**Nguyên nhân**: Chrome đang chạy

**Giải pháp**:
1. Đóng hoàn toàn Chrome
2. Mở Task Manager (Ctrl+Shift+Esc)
3. Tìm "chrome.exe" và End Task tất cả

### Lỗi: "Permission denied"

**Nguyên nhân**: Không có quyền truy cập thư mục

**Giải pháp**: Chạy tool với quyền Administrator
- Click chuột phải vào `chrome_profile_manager.py`
- Chọn "Run as administrator"

## Câu hỏi thường gặp

**Q: Tool có an toàn không?**

A: Hoàn toàn an toàn! Code nguồn mở, chỉ copy file, không kết nối internet, không thu thập dữ liệu.

**Q: Mất bao lâu để backup?**

A: Tùy kích thước profile:
- Profile nhỏ (< 100MB): 10-30 giây
- Profile trung bình (100-500MB): 1-2 phút
- Profile lớn (> 1GB): 3-5 phút

**Q: Có thể backup nhiều profile cùng lúc không?**

A: Hiện tại phải backup từng profile một. Nếu có nhiều profile, chạy backup nhiều lần.

**Q: Restore có ghi đè dữ liệu không?**

A: Tool sẽ hỏi xác nhận trước khi ghi đè. Bạn cũng có thể restore với tên profile khác.

**Q: File backup có mã hóa không?**

A: File ZIP thông thường, không mã hóa. Nếu cần bảo mật, bạn có thể:
- Dùng 7-Zip để nén lại với mật khẩu
- Lưu vào ổ đĩa mã hóa

**Q: Làm sao biết dữ liệu không bị mất hay thay đổi?**

A: Tool có hệ thống xác minh tính toàn vẹn 3 lớp:
1. **Tính checksum (SHA256)** của dữ liệu gốc trước khi backup
2. **Kiểm tra file ZIP** ngay sau khi tạo, nếu lỗi sẽ xóa và báo lỗi
3. **So sánh checksum** sau khi restore để đảm bảo dữ liệu khớp 100%

Đã được test và xác minh: **Dữ liệu được bảo toàn 100%** (chạy `python test_integrity.py` để tự kiểm tra)

## Khắc phục sự cố nâng cao

### Profile bị lỗi sau khi restore

1. Xóa profile vừa restore
2. Mở Chrome, tạo profile mới với tên giống cũ
3. Đóng Chrome
4. Restore lại

### Chrome không nhận profile

1. Kiểm tra tên profile có đúng không (Default, Profile 1, Profile 2...)
2. Đảm bảo restore đúng vị trí: `C:\Users\[TÊN_USER]\AppData\Local\Google\Chrome\User Data`

## Test tính toàn vẹn dữ liệu

Tool đi kèm script test để bạn có thể tự xác minh:

```bash
python test_integrity.py
```

Script sẽ:
- Tạo dữ liệu mẫu giống Chrome profile
- Test backup và restore
- So sánh checksums
- Báo cáo kết quả chi tiết

**Kết quả mong đợi:**
```
✅✅✅ TẤT CẢ TESTS PASS - DỮ LIỆU ĐƯỢC BẢO TOÀN 100%!
```

## Đảm bảo kỹ thuật

### Cơ chế xác minh tính toàn vẹn

1. **SHA-256 Checksum:**
   - Tool tính checksum của tất cả files quan trọng
   - Bao gồm: Bookmarks, History, Login Data, Preferences, Extensions, Cookies, v.v.
   - Lưu vào metadata để so sánh sau này

2. **ZIP Validation:**
   - Kiểm tra file ZIP ngay sau khi tạo
   - Xác minh không có file bị hỏng
   - Đảm bảo chứa đầy đủ dữ liệu Chrome

3. **Post-Restore Verification:**
   - Tính lại checksum sau khi restore
   - So sánh với checksum gốc
   - Báo cáo chi tiết nếu có khác biệt

### Files quan trọng được bảo vệ

Tool đặc biệt quan tâm đến các files này:
- `Bookmarks` - Dấu trang
- `History` - Lịch sử
- `Login Data` - Mật khẩu đã lưu
- `Preferences` - Cài đặt
- `Web Data` - Dữ liệu web (autofill, v.v.)
- `Cookies` - Cookies
- `Extensions` - Tiện ích mở rộng
- `Favicons` - Biểu tượng trang web

Tất cả đều được checksum và xác minh!

## Liên hệ & Hỗ trợ

Nếu gặp vấn đề, vui lòng:
1. Đọc kỹ phần "Xử lý lỗi" ở trên
2. Kiểm tra lại các bước đã làm đúng chưa
3. Mô tả chi tiết lỗi để được hỗ trợ

## License

Tool miễn phí, sử dụng tự do cho mục đích cá nhân.

---

**Chúc bạn sử dụng thành công!** 🎉
