from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
import os
import platform


# Đăng ký font hỗ trợ tiếng Việt
def register_vietnamese_font():
    """Đăng ký font hỗ trợ tiếng Việt"""
    try:
        if platform.system() == 'Windows':
            font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/times.ttf",
                "C:/Windows/Fonts/calibri.ttf",
            ]
        elif platform.system() == 'Darwin':
            font_paths = [
                "/System/Library/Fonts/Arial.ttf",
                "/System/Library/Fonts/Helvetica.ttf",
            ]
        else:
            font_paths = [
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/arial/arial.ttf",
            ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont('VietnameseFont', font_path))
                return 'VietnameseFont'
        return 'Helvetica'
    except:
        return 'Helvetica'


FONT_NAME = register_vietnamese_font()


def generate_contract_pdf(contract_data, filename=None):
    """
    Tạo file PDF hợp đồng thuê xe - Hỗ trợ tiếng Việt
    
    Args:
        contract_data (dict): Dữ liệu hợp đồng
        filename (str): Đường dẫn file output (nếu None thì tự tạo)
    
    Returns:
        str: Đường dẫn file PDF đã tạo
    """
    
    # Xử lý đường dẫn file
    if filename is None:
        os.makedirs("contracts", exist_ok=True)
        filename = os.path.join("contracts", f"HopDong_{contract_data['rental_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    
    # Đảm bảo thư mục chứa file tồn tại
    dirname = os.path.dirname(filename)
    if dirname:
        os.makedirs(dirname, exist_ok=True)
    
    # Tạo document
    doc = SimpleDocTemplate(filename, pagesize=A4,
                           rightMargin=20*mm, leftMargin=20*mm,
                           topMargin=20*mm, bottomMargin=20*mm)
    
    styles = getSampleStyleSheet()
    
    # Tạo style với font hỗ trợ tiếng Việt
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=12,
        textColor=colors.darkblue,
        fontName=FONT_NAME
    )
    
    heading_style = ParagraphStyle(
        'HeadingStyle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=6,
        textColor=colors.darkblue,
        fontName=FONT_NAME
    )
    
    normal_style = ParagraphStyle(
        'NormalStyle',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=4,
        fontName=FONT_NAME
    )
    
    footer_style = ParagraphStyle(
        'FooterStyle',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        fontName=FONT_NAME
    )
    
    # Nội dung hợp đồng
    story = []
    
    # ============ TIÊU ĐỀ ============
    story.append(Paragraph("HỢP ĐỒNG THUÊ XE", title_style))
    story.append(Spacer(1, 10))
    
    # ============ THÔNG TIN CHUNG ============
    story.append(Paragraph("THÔNG TIN HỢP ĐỒNG", heading_style))
    story.append(Spacer(1, 5))
    
    info_data = [
        ["Mã hợp đồng:", contract_data.get('rental_id', '')],
        ["Ngày hợp đồng:", contract_data.get('contract_date', datetime.now().strftime("%d/%m/%Y"))],
        ["Ngày thuê:", contract_data.get('rent_date', '')],
        ["Ngày trả:", contract_data.get('return_date', '')],
        ["Số ngày thuê:", f"{contract_data.get('days', 0)} ngày"],
    ]
    
    info_table = Table(info_data, colWidths=[80*mm, 80*mm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10))
    
    # ============ THÔNG TIN KHÁCH HÀNG ============
    story.append(Paragraph("THÔNG TIN KHÁCH HÀNG", heading_style))
    story.append(Spacer(1, 5))
    
    customer_data = [
        ["Tên khách hàng:", contract_data.get('customer_name', '')],
        ["Số điện thoại:", contract_data.get('customer_phone', '')],
        ["Địa chỉ:", contract_data.get('customer_address', '')],
    ]
    
    if contract_data.get('customer_id_card'):
        customer_data.append(["Số CMND/CCCD:", contract_data.get('customer_id_card', '')])
    
    customer_table = Table(customer_data, colWidths=[80*mm, 80*mm])
    customer_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(customer_table)
    story.append(Spacer(1, 10))
    
    # ============ THÔNG TIN XE ============
    story.append(Paragraph("THÔNG TIN XE", heading_style))
    story.append(Spacer(1, 5))
    
    car_data = [
        ["Mã xe:", contract_data.get('car_id', '')],
        ["Hãng xe:", contract_data.get('brand', '')],
        ["Model:", contract_data.get('model', '')],
        ["Biển số:", contract_data.get('license_plate', '')],
        ["Năm sản xuất:", contract_data.get('year', '')],
    ]
    
    car_table = Table(car_data, colWidths=[80*mm, 80*mm])
    car_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(car_table)
    story.append(Spacer(1, 10))
    
    # ============ CHI TIẾT TÀI CHÍNH ============
    story.append(Paragraph("CHI TIẾT TÀI CHÍNH", heading_style))
    story.append(Spacer(1, 5))
    
    rental_cost = contract_data.get('rental_cost', 0)
    deposit = contract_data.get('deposit', 0)
    total_paid = contract_data.get('total_paid', 0)
    total_amount = rental_cost + deposit
    
    finance_data = [
        ["Tiền thuê xe:", f"{format_currency(rental_cost)} đ"],
        ["Tiền đặt cọc:", f"{format_currency(deposit)} đ"],
        ["Tổng tiền:", f"{format_currency(total_amount)} đ"],
        ["Đã thanh toán:", f"{format_currency(total_paid)} đ"],
        ["Còn lại:", f"{format_currency(total_amount - total_paid)} đ"],
    ]
    
    finance_table = Table(finance_data, colWidths=[80*mm, 80*mm])
    finance_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('TEXTCOLOR', (1, 2), (1, 2), colors.red),
        ('TEXTCOLOR', (1, 4), (1, 4), colors.red),
    ]))
    story.append(finance_table)
    story.append(Spacer(1, 15))
    
    # ============ ĐIỀU KHOẢN ============
    story.append(Paragraph("ĐIỀU KHOẢN HỢP ĐỒNG", heading_style))
    story.append(Spacer(1, 5))
    
    terms = [
        "1. Bên thuê có trách nhiệm giữ gìn xe cẩn thận trong suốt thời gian thuê.",
        "2. Xe chỉ được sử dụng đúng mục đích, không được cho thuê lại hoặc thế chấp.",
        "3. Bên thuê chịu trách nhiệm bồi thường nếu xe bị hư hỏng hoặc mất mát.",
        "4. Thời gian trả xe đúng theo thỏa thuận, quá hạn sẽ bị phạt theo quy định.",
        "5. Tiền cọc sẽ được hoàn trả sau khi trả xe và kiểm tra tình trạng xe.",
        "6. Mọi tranh chấp sẽ được giải quyết tại cơ quan có thẩm quyền.",
    ]
    
    for term in terms:
        story.append(Paragraph(term, normal_style))
    story.append(Spacer(1, 15))
    
    # ============ CHỮ KÝ ============
    sign_data = [
        ["KHÁCH HÀNG", "ĐẠI DIỆN CÔNG TY"],
        ["(Ký, ghi rõ họ tên)", "(Ký, ghi rõ họ tên)"],
        ["", ""],
        ["Ngày ... tháng ... năm ...", "Ngày ... tháng ... năm ..."],
    ]
    
    sign_table = Table(sign_data, colWidths=[90*mm, 90*mm])
    sign_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 15),
        ('LINEBELOW', (0, 2), (1, 2), 0.5, colors.grey),
    ]))
    story.append(sign_table)
    story.append(Spacer(1, 10))
    
    # ============ FOOTER ============
    story.append(Paragraph("Hợp đồng được lập thành 02 bản, mỗi bên giữ 01 bản.", footer_style))
    story.append(Paragraph(f"Ngày lập: {datetime.now().strftime('%d/%m/%Y %H:%M')}", footer_style))
    story.append(Paragraph("© 2026 - Hệ Thống Quản Lý Cho Thuê Xe", footer_style))
    
    # Tạo PDF
    doc.build(story)
    return filename


def format_currency(value):
    """Format số tiền"""
    try:
        return f"{int(value):,}".replace(',', '.')
    except:
        return "0"