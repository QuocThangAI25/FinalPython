# utils/invoice_pdf.py
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import platform


def register_vietnamese_font():
    """Đăng ký font hỗ trợ tiếng Việt"""
    try:
        if platform.system() == 'Windows':
            font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/times.ttf",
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
            ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont('VietnameseFont', font_path))
                return 'VietnameseFont'
        return 'Helvetica'
    except:
        return 'Helvetica'


FONT_NAME = register_vietnamese_font()


def format_currency(value):
    try:
        return f"{int(value):,}".replace(',', '.')
    except:
        return "0"


def generate_invoice_pdf(invoice_data, filename=None):
    """Tạo hóa đơn PDF"""
    
    if filename is None:
        os.makedirs("invoices", exist_ok=True)
        filename = os.path.join("invoices", f"HoaDon_{invoice_data['rental_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf")
    
    dirname = os.path.dirname(filename)
    if dirname:
        os.makedirs(dirname, exist_ok=True)
    
    doc = SimpleDocTemplate(filename, pagesize=A4,
                           rightMargin=20*mm, leftMargin=20*mm,
                           topMargin=20*mm, bottomMargin=20*mm)
    
    styles = getSampleStyleSheet()
    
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
    
    bold_style = ParagraphStyle(
        'BoldStyle',
        parent=styles['Normal'],
        fontSize=11,
        fontName=FONT_NAME,
        spaceAfter=4
    )
    
    footer_style = ParagraphStyle(
        'FooterStyle',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        fontName=FONT_NAME
    )
    
    story = []
    
    # ===== TIÊU ĐỀ =====
    story.append(Paragraph("PHIẾU THU KIÊM HÓA ĐƠN", title_style))
    story.append(Spacer(1, 10))
    
    # ===== THÔNG TIN CHUNG =====
    story.append(Paragraph("THÔNG TIN HÓA ĐƠN", heading_style))
    story.append(Spacer(1, 5))
    
    info_data = [
        ["Mã hợp đồng:", invoice_data.get('rental_id', '')],
        ["Ngày thanh toán:", invoice_data.get('payment_date', '')],
        ["Khách hàng:", invoice_data.get('customer_name', '')],
        ["Phương tiện:", f"{invoice_data.get('brand', '')} {invoice_data.get('model', '')}"],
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
    
    # ===== CHI TIẾT TÀI CHÍNH =====
    story.append(Paragraph("CHI TIẾT TÀI CHÍNH", heading_style))
    story.append(Spacer(1, 5))
    
    finance_data = [
        ["Tiền thuê xe:", f"{format_currency(invoice_data.get('rental_cost', 0))} đ"],
        ["Tiền đặt cọc:", f"{format_currency(invoice_data.get('deposit', 0))} đ"],
        ["Đã thanh toán:", f"{format_currency(invoice_data.get('total_paid', 0))} đ"],
        ["", ""],
        ["TỔNG CỘNG:", f"{format_currency(invoice_data.get('total_amount', 0))} đ"],
        ["CÒN LẠI:", f"{format_currency(invoice_data.get('remaining_amount', 0))} đ"],
    ]
    
    finance_table = Table(finance_data, colWidths=[80*mm, 80*mm])
    finance_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('TEXTCOLOR', (1, 4), (1, 4), colors.red),
        ('TEXTCOLOR', (1, 5), (1, 5), colors.red),
        ('FONTNAME', (1, 4), (1, 4), FONT_NAME),
        ('FONTNAME', (1, 5), (1, 5), FONT_NAME),
    ]))
    story.append(finance_table)
    story.append(Spacer(1, 10))
    
    # ===== PHƯƠNG THỨC THANH TOÁN =====
    story.append(Paragraph("PHƯƠNG THỨC THANH TOÁN", heading_style))
    story.append(Spacer(1, 5))
    
    payment_data = [
        ["Hình thức:", invoice_data.get('payment_method', 'Tiền mặt')],
        ["Mã giao dịch:", invoice_data.get('reference_number', 'N/A')],
        ["Ghi chú:", invoice_data.get('notes', 'Không có')],
    ]
    
    payment_table = Table(payment_data, colWidths=[80*mm, 80*mm])
    payment_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(payment_table)
    story.append(Spacer(1, 15))
    
    # ===== CHỮ KÝ =====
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
        ('FONTNAME', (0, 0), (-1, 1), FONT_NAME),
        ('PADDING', (0, 0), (-1, -1), 15),
        ('LINEBELOW', (0, 2), (1, 2), 0.5, colors.grey),
    ]))
    story.append(sign_table)
    story.append(Spacer(1, 10))
    
    # ===== FOOTER =====
    story.append(Paragraph("Hóa đơn được lập thành 02 bản, mỗi bên giữ 01 bản.", footer_style))
    story.append(Paragraph("© 2026 - Hệ Thống Quản Lý Cho Thuê Xe", footer_style))
    
    doc.build(story)
    return filename