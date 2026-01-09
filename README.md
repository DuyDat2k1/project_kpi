# Project KPI Module (project_kpi)

## 1. Mô tả bài toán

Công ty đang sử dụng **Odoo Project** để quản lý công việc theo từng Project và Task. Ban lãnh đạo có nhu cầu xây dựng một hệ thống **đánh giá KPI nội bộ** với các yêu cầu:

* Lập **kế hoạch KPI năm** cho từng **phòng ban**
* Theo dõi **KPI theo tháng** cho từng **nhân sự**
* Tự động **tính điểm KPI** dựa trên kết quả thực tế
* Tổng hợp, báo cáo KPI theo **tháng / năm / nhân sự / phòng ban**
* **Không sử dụng module KPI bên ngoài**, tận dụng module **Project** có sẵn

Module **project_kpi** được xây dựng để đáp ứng các yêu cầu trên, đảm bảo:

* Không chỉnh sửa code core Odoo
* Dễ bảo trì, dễ mở rộng
* Tuân thủ Odoo Coding Guidelines

---

## 2. Ý tưởng & Giải pháp

* **Project** đại diện cho **kế hoạch KPI năm của một phòng ban**
* **Task** đại diện cho **KPI của một tháng cho một nhân sự**
* Các chỉ số KPI được khai báo dưới dạng **custom field**
* Điểm KPI được tính bằng **computed field** (`@api.depends`)
* Báo cáo KPI sử dụng **Tree / Pivot / Graph view** của Odoo

---

## 3. Cách cài đặt module

### Cách 1: Clone source code từ GitHub (khuyến nghị)

#### Bước 1: Clone repository

Trên server hoặc máy local đang chạy Odoo, di chuyển vào thư mục `addons` (hoặc custom addons), sau đó chạy lệnh:

```bash
git clone https://devops.intechgroup.vn/datnv/project_kpi.git
```

Ví dụ:

```bash
cd /odoo/custom-addons
git clone clone https://devops.intechgroup.vn/datnv/project_kpi.git
```

📌 Sau khi clone xong, cấu trúc thư mục sẽ là:

```
custom-addons/
└── project_kpi/
    ├── __manifest__.py
    ├── models/
    ├── views/
    ├── security/
    └── README.md
```

---

#### Bước 2: Restart Odoo server

Sau khi clone module, cần restart Odoo để hệ thống nhận module mới.

Ví dụ:

```bash
sudo service odoo restart
```

Hoặc nếu chạy bằng command:

```bash
./odoo-bin -c odoo.conf
```

---

#### Bước 3: Cập nhật danh sách ứng dụng

1. Đăng nhập Odoo với quyền **Administrator**
2. Vào menu **Apps**
3. Nhấn **Update Apps List**

---

#### Bước 4: Cài đặt module

1. Trong **Apps**, tìm module **Project KPI**
2. Nhấn **Install**

---

### Cách 2: Copy thủ công (không khuyến nghị)

* Download source code từ GitHub (Download ZIP)
* Giải nén và copy thư mục `project_kpi` vào thư mục `addons`
* Thực hiện lại các bước **Restart Odoo → Update Apps List → Install**

⚠️ Cách này **không phù hợp cho làm việc nhóm** và **khó quản lý version**.

---

## 4. Cách sử dụng

### 4.1 Tạo kế hoạch KPI năm (Project)

1. Vào **Project**
2. Tạo một Project mới cho từng **phòng ban & năm**
3. Nhập các thông tin:

   * Năm kế hoạch
   * Phòng ban
   * KPI mục tiêu năm
4. Hệ thống sẽ tự động hiển thị:

   * Tổng điểm KPI đạt được của năm

---

### 4.2 Khai báo KPI theo tháng (Task)

1. Trong Project KPI năm, tạo các **Task**
2. Mỗi Task tương ứng với **1 tháng / 1 nhân sự**
3. Nhập các thông tin KPI:

   * Tháng đánh giá (01–12)
   * Nhân sự phụ trách
   * Trọng số KPI (%)
   * KPI mục tiêu
   * KPI thực tế
4. Hệ thống tự động tính **Điểm KPI** (readonly)

---

### 4.3 Xem báo cáo KPI

Vào menu **Báo cáo KPI**, người dùng có thể:

* Xem **Danh sách KPI** (Tree view)
* Phân tích KPI bằng **Pivot view**:

  * Theo tháng
  * Theo nhân sự
  * Theo Project / phòng ban
* Xem biểu đồ KPI bằng **Graph view**

---

## 5. Giải thích logic tính KPI

### 5.1 Công thức tính

Điểm KPI được tính theo công thức:

```
Điểm KPI = (KPI thực tế / KPI mục tiêu) × Trọng số
```

---

### 5.2 Quy tắc giới hạn điểm

* Điểm KPI **không nhỏ hơn 0**
* Điểm KPI **không vượt quá 120% trọng số**

Ví dụ:

* Trọng số: 10%
* Điểm tối đa: 12 điểm

---

### 5.3 Xử lý dữ liệu rỗng

* Nếu KPI mục tiêu = 0 hoặc không nhập → Điểm KPI = 0
* Tránh chia cho 0
* Không hard-code giá trị

---

### 5.4 Tổng hợp KPI năm

* Điểm KPI năm của Project = **Tổng điểm KPI của các Task thuộc Project**
* Giá trị này được tính tự động bằng **computed field**

---

## 6. Lợi ích của giải pháp

* Chuẩn hóa quy trình KPI nội bộ
* Tận dụng tối đa Project & Task có sẵn trong Odoo
* Giảm phụ thuộc module bên ngoài
* Dễ dàng mở rộng thêm:

  * KPI theo quý
  * Dashboard KPI
  * Thưởng / đánh giá cuối năm

---

## 7. Kết luận

Module **project_kpi** đáp ứng đầy đủ yêu cầu nghiệp vụ:

* Quản lý kế hoạch KPI năm
* Theo dõi KPI theo tháng
* Tính điểm KPI tự động
* Báo cáo KPI rõ ràng, trực quan

<<<<<<< HEAD
Giải pháp đảm bảo **đúng nghiệp vụ – đúng kỹ thuật – dễ bảo trì**.
>>>>>>> origin/feature/Project_kpi
=======
Giải pháp đảm bảo **đúng nghiệp vụ – đúng kỹ thuật – dễ bảo trì**.
>>>>>>> feature/Project_kpi
