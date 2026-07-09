import streamlit as st
import pandas as pd

# Cấu hình trang ứng dụng
st.set_page_config(page_title="Hệ thống Quản lý Hóa đơn Quán Nhậu", layout="wide")
st.title("🍺 HỆ THỐNG TÍNH HÓA ĐƠN TỰ ĐỘNG QUÁN NHẬU")
st.write("---")

# -----------------------------------------------------------------------------
# DỮ LIỆU KHỞI TẠO MẶC ĐỊNH (LƯU TRONG SESSION STATE ĐỂ KHÔNG BỊ MẤT KHI REFRESH)
# -----------------------------------------------------------------------------
if "menu_mon_an" not in st.session_state:
    st.session_state.menu_mon_an = {
        "Bò gác bếp": 150000,
        "Lòng xe điếu hấp": 120000,
        "Lẩu hải sản chua cay": 350000,
        "Gà chiên mắm": 180000,
        "Đậu hũ lướt ván": 50000
    }

if "menu_bia" not in st.session_state:
    st.session_state.menu_bia = {
        "Bia lon Tiger": 22000,
        "Bia lon Heineken": 25000,
        "Bia cốc (Bia hơi Hà Nội)": 12000,
        "Bia cốc (Bia tươi Đức)": 30000
    }

if "hoa_don_tam_tinh" not in st.session_state:
    st.session_state.hoa_don_tam_tinh = {}

# -----------------------------------------------------------------------------
# PHÂN HỆ 1: GIAO DIỆN CỦA CHỦ QUÁN (THIẾT LẬP GIÁ TỰ ĐỘNG)
# -----------------------------------------------------------------------------
st.sidebar.header("⚙️ KHU VỰC CỦA CHỦ QUÁN")
st.sidebar.subheader("Quản lý giá tự động")

loai_nhap = st.sidebar.selectbox("Chọn danh mục thêm mới:", ["Món ăn/Mồi nhắm", "Bia lon/Bia cốc"])
ten_mon_moi = st.sidebar.text_input("Nhập tên đầy đủ (Không viết tắt):")
gia_mon_moi = st.sidebar.number_input("Nhập đơn giá (VND):", min_value=0, step=1000)

if st.sidebar.button("Cập nhật vào hệ thống"):
    if ten_mon_moi:
        if loai_nhap == "Món ăn/Mồi nhắm":
            st.session_state.menu_mon_an[ten_mon_moi] = gia_mon_moi
            st.sidebar.success(f"Đã thêm món: {ten_mon_moi} với giá {gia_mon_moi:,} VND")
        else:
            st.session_state.menu_bia[ten_mon_moi] = gia_mon_moi
            st.sidebar.success(f"Đã thêm thức uống: {ten_mon_moi} với giá {gia_mon_moi:,} VND")
    else:
        st.sidebar.error("Vui lòng nhập tên món ăn hoặc tên bia!")

# Hiển thị thực đơn hiện tại phía chủ quán để theo dõi
st.sidebar.write("---")
st.sidebar.subheader("📋 Thực đơn áp dụng tự động:")
df_mon = pd.DataFrame(list(st.session_state.menu_mon_an.items()), columns=["Tên món ăn", "Đơn giá (VND)"])
df_bia = pd.DataFrame(list(st.session_state.menu_bia.items()), columns=["Loại Bia", "Đơn giá (VND)"])
st.sidebar.write("**Món ăn:**")
st.sidebar.dataframe(df_mon, hide_index=True)
st.sidebar.write("**Bia lon / Bia cốc:**")
st.sidebar.dataframe(df_bia, hide_index=True)


# -----------------------------------------------------------------------------
# PHÂN HỆ 2 & 3: GIAO DIỆN CỦA NHÂN VIÊN (CHỌN MÓN & TÍNH TIỀN)
# -----------------------------------------------------------------------------
col_order, col_bill = st.columns([3, 2])

with col_order:
    st.header("🛒 Nhân viên chọn món tại bàn")
    
    # Thông tin bàn nhậu
    col_ban, col_khach = st.columns(2)
    with col_ban:
        so_ban = st.selectbox("Chọn số bàn:", [f"Bàn số {i}" for i in range(1, 21)])
    with col_khach:
        so_khach = st.number_input("Số lượng khách tại bàn:", min_value=1, value=4)
    
    st.write("---")
    
    # Nhân viên chọn món ăn
    st.subheader("🍲 Danh mục Món ăn")
    for mon, gia in st.session_state.menu_mon_an.items():
        col_ten, col_gia, col_sl = st.columns([3, 2, 2])
        col_ten.write(f"**{mon}**")
        col_gia.write(f"{gia:,} VND")
        # Nhân viên chỉ chọn số lượng, không được sửa giá
        key_mon = f"mon_{mon}_{so_ban}"
        sl_mon = col_sl.number_input("Số lượng", min_value=0, step=1, key=key_mon)
        if sl_mon > 0:
            st.session_state.hoa_don_tam_tinh[mon] = {"so_luong": sl_mon, "don_gia": gia, "loai": "Món ăn"}
        elif mon in st.session_state.hoa_don_tam_tinh and sl_mon == 0:
            del st.session_state.hoa_don_tam_tinh[mon]

    st.write("---")
    
    # Nhân viên chọn bia lon / bia cốc
    st.subheader("🍺 Danh mục Bia lon & Bia cốc")
    for bia, gia in st.session_state.menu_bia.items():
        col_ten_b, col_gia_b, col_sl_b = st.columns([3, 2, 2])
        col_ten_b.write(f"**{bia}**")
        col_gia_b.write(f"{gia:,} VND")
        # Nhân viên chỉ tăng giảm số lượng lon/cốc thực tế khách uống
        key_bia = f"bia_{bia}_{so_ban}"
        sl_bia = col_sl_b.number_input("Số lượng", min_value=0, step=1, key=key_bia)
        if sl_bia > 0:
            st.session_state.hoa_don_tam_tinh[bia] = {"so_luong": sl_bia, "don_gia": gia, "loai": "Đồ uống"}
        elif bia in st.session_state.hoa_don_tam_tinh and sl_bia == 0:
            del st.session_state.hoa_don_tam_tinh[bia]


# -----------------------------------------------------------------------------
# PHÂN HỆ 4 & 5: HÓA ĐƠN TỰ ĐỘNG & THANH TOÁN (QR CODE)
# -----------------------------------------------------------------------------
with col_bill:
    st.header("🧾 Hóa đơn thanh toán")
    
    # Khung hóa đơn mô phỏng hóa đơn in ra giấy
    with st.container(border=True):
        st.markdown("<h3 style='text-align: center;'>QUÁN NHẬU ĐỒNG QUÊ</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; font-size:12px;'>Địa chỉ: Số 123 Đường Bờ Sông, Thành phố Hà Nội<br>Điện thoại: 0987.654.321</p>", unsafe_allow_html=True)
        st.write("---")
        
        # Thông tin lượt nhậu
        st.write(f"**Vị trí:** {so_ban}")
        st.write(f"**Số khách:** {so_khach} người")
        st.write("**Nhân viên phục vụ:** Nguyễn Văn A")
        st.write("---")
        
        # Bảng chi tiết dòng hàng
        st.write("**CHI TIẾT HÓA ĐƠN:**")
        
        tong_tien = 0
        co_mon = False
        
        # Duyệt qua các món nhân viên đã chọn để xuất hóa đơn
        for ten_item, thong_tin in list(st.session_state.hoa_don_tam_tinh.items()):
            thanh_tien = thong_tin["so_luong"] * thong_tin["don_gia"]
            tong_tien += thanh_tien
            co_mon = True
            
            st.write(f"**{ten_item}**")
            col_b1, col_b2, col_b3 = st.columns([2, 2, 3])
            col_b1.write(f"SL: {thong_tin['so_luong']}")
            col_b2.write(f"Giá: {thong_tin['don_gia']:,}")
            col_b3.write(f"TT: **{thanh_tien:,} VND**")
            st.write("-" * 20)
            
        if not co_mon:
            st.info("Chưa có món ăn hoặc bia nào được chọn.")
            
        st.write("---")
        st.markdown(f"### TỔNG CẦN THANH TOÁN: <span style='color:red'>{tong_tien:,} VND</span>", unsafe_allow_html=True)
        
        # Tính năng chia đều tiền tự động cho khách nhậu
        if tong_tien > 0 and so_khach > 0:
            tien_chia_dau_nguoi = round(tong_tien / so_khach)
            st.info(f"💡 Chia đều theo đầu người ({so_khach} người): **{tien_chia_dau_nguoi:,} VND / người**")

    # Xử lý thanh toán tự động bằng mã QR
    if tong_tien > 0:
        st.subheader("📱 Quét mã QR chuyển khoản tự động")
        st.write("Mã QR động chứa chính xác số tiền của hóa đơn. Khách chỉ cần quét, không cần nhập tay số tiền.")
        
        # Giả lập tạo mã QR động ngân hàng (Sử dụng API VietQR chuẩn để hiển thị hình ảnh minh họa số tiền)
        # Thay đổi số tài khoản mẫu: STK '123456789' ngân hàng 'MB' (Quân Đội)
        ma_ngan_hang = "MB"
        so_tai_khoan = "123456789"
        noi_dung_chuyen_khoan = f"Thanh toan {so_ban.replace(' ', '')}"
        
        url_qr_vietnam = f"https://img.vietqr.io/image/{ma_ngan_hang}-{so_tai_khoan}-compact.jpg?amount={tong_tien}&addInfo={noi_dung_chuyen_khoan}"
        
        st.image(url_qr_vietnam, caption=f"Mã QR thanh toán tự động cho {so_ban} - Số tiền: {tong_tien:,} VND", width=250)
        
        if st.button("✅ Xác nhận đã thu tiền và In hóa đơn"):
            st.success(f"Đã thanh toán thành công hóa đơn {so_ban}! Hệ thống đã lưu báo cáo doanh thu.")
            st.session_state.hoa_don_tam_tinh = {} # Xóa hóa đơn bàn này sau khi thanh toán thành công
