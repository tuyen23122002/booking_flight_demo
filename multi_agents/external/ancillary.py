def search_luggage_info() -> str:
    free_luggage = """
    Quy định hành lý sách tay:
    Hạng Thương gia/Phổ thông đặc biệt: tổng trọng lượng hành lý xách tay không vượt quá 18kg. Bao gồm 02 kiện hành lý (mỗi kiện không quá 10kg) và 01 phụ kiện.
    Hạng Phổ thông: tổng trọng lượng hành lý xách tay không vượt quá 12kg. Bao gồm 01 kiện hành lý (không quá 10kg) và 01 phụ kiện.
    """

    pay_luggage = """
    Quy định hành lý ký gửi (mua thêm): 1 kiện tối đa không quá 23kg kích thước 56x40x23 giá 600.000 VND / 1 kiện. Có thể mua nhiều kiện
    """

    return free_luggage + "\n\n" + pay_luggage


def search_meal_info() -> str:
    info = """
    Suất ăn trên máy bay:

    1. **Suất ăn cơ bản (Có sẵn trên chuyến bay):** 
        - Giá: 150,000 VND
        - Bao gồm một bữa ăn tiêu chuẩn với các món ăn truyền thống của Việt Nam.

    2. **Suất ăn chay:**
        - Giá: 180,000 VND
        - Dành cho hành khách ăn chay với các món ăn được chế biến từ rau củ và trái cây tươi.

    3. **Suất ăn quốc tế:**
        - Giá: 200,000 VND
        - Bao gồm các món ăn quốc tế hiện đại với đủ khẩu phần dinh dưỡng.

    Hạng Thương gia: Đã bao gồm suất ăn quốc tế
    Hạng Phổ thông đặc biệt: Đã bao gồm suất ăn cơ bản
    Hạng Phổ thông: Chưa có 
    """

    return info


def search_insurance_info() -> str:
    info = """
    Bảo hiểm Du lịch toàn diện TripCARE san sẻ cùng hành khách những rủi ro có thể xảy ra suốt hành trình. Với TripCARE, hành khách có thể an tâm tận hưởng trọn vẹn chuyến đi với những quyền lợi bảo hiểm cao nhất và toàn diện nhất.
    • Bồi hoàn chi phí y tế phát sinh do tai nạn hay ốm đau (không loại trừ dịch bệnh trong hành trình Quốc tế Khứ hồi)
    • Quyền lợi bảo hiểm tai nạn cá nhân lên đến 1.68 tỷ đồng
    • Hỗ trợ y tế và cứu trợ khẩn cấp 24/7
    • Chi trả chi phí vé máy bay không được hoàn trong trường hợp khẩn cấp
    • Quyền lợi bảo hiểm cho chuyến bay/hành lý chậm trễ hoặc thất lạc/hư hỏng hành lý

    Hạng Thương gia: Đã bao gồm gói bảo hiểm du lịch TripCARE
    Hạng Phổ thông đặc biệt: Đã bao gồm gói bảo hiểm du lịch TripCARE
    Hạng Phổ thông: Chưa có 
    """

    return info


def search_first_class() -> str:
    info = """
    Chính sách cho hạng thương gia được hưởng các dịch vụ sau:
    Hành lý: Mỗi hành khách được phép mang theo 18kg hành lý xách tay (bao gồm 2 kiện chính và 1 phụ kiện) cùng với 32kg hành lý ký gửi.
    Phòng chờ hạng Thương gia hay Phòng khách Bông Sen có khu vực phục vụ đồ ăn uống và khu vực nghỉ ngơi.
    Suất ăn và thức uống: Sẽ phục vụ các suất ăn theo phong cách Á - Âu, mang đậm hương vị nền ẩm thực của điểm đến
    Hệ thống giải trí vượt trội: trang bị hệ thống giải trí AVOD hiện đại, tích hợp nhiều loại hình giải trí như phim ảnh, âm nhạc, tạp chí đa lĩnh vực ở mỗi ghế Thương gia.
    Các dịch vụ ưu tiên khác
    Hành khách mua vé hạng Thương gia sẽ có những đặc quyền ưu tiên trong tất cả dịch vụ mặt đất cũng như trên không như sử dụng phòng khách Bông Sen, quầy làm thủ tục ưu tiên, lối lên/xuống máy bay chuyên biệt, gắn thẻ hành lý ưu tiên, miễn phí chọn chỗ trước, sử dụng xe riêng đưa đón ra máy bay
    """
    return info


