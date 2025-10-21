# -*- coding: utf-8 -*-
"""
Script chuyển đổi danh sách trúng tuyển từ PDF sang CSV
Định dạng bảng: STT | SBD | Họ tên | Ngành trúng tuyển
"""

import re
import csv
import pdfplumber
import os
from typing import List, Tuple, Optional


def extract_table_data(pdf_path: str) -> Tuple[List[str], List[List[str]]]:
    """
    Trích xuất dữ liệu từ PDF
    
    Args:
        pdf_path: Đường dẫn đến file PDF
        
    Returns:
        Tuple (header, rows) - Header và danh sách các dòng dữ liệu
    """
    header = []
    rows = []
    header_found = False
    
    with pdfplumber.open(pdf_path) as pdf:
        print(f"📄 Đang xử lý {len(pdf.pages)} trang...")
        
        for page_num, page in enumerate(pdf.pages, 1):
            # Thử extract dưới dạng table trước
            tables = page.extract_tables()
            
            if tables:
                for table in tables:
                    for row in table:
                        if not row or all(cell is None or str(cell).strip() == '' for cell in row):
                            continue
                        
                        # Làm sạch dữ liệu
                        cleaned_row = [str(cell).strip() if cell else '' for cell in row]
                        
                        # Tìm header
                        if not header_found:
                            row_text = ' '.join(cleaned_row)
                            if re.search(r'STT.*SBD.*Họ.*tên', row_text, re.IGNORECASE):
                                header = cleaned_row
                                header_found = True
                                print(f"✓ Tìm thấy header tại trang {page_num}")
                                continue
                        
                        # Thêm dòng dữ liệu (kiểm tra STT là số)
                        if header_found and cleaned_row[0].strip().isdigit():
                            rows.append(cleaned_row)
            
            # Nếu không extract được bằng table, dùng text
            if not tables or not header_found:
                text = page.extract_text()
                if text:
                    lines = text.split('\n')
                    
                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue
                        
                        # Tìm header
                        if not header_found and re.search(r'STT.*SBD.*Họ.*tên', line, re.IGNORECASE):
                            # Tách header bằng nhiều khoảng trắng
                            header = re.split(r'\s{2,}', line)
                            header_found = True
                            print(f"✓ Tìm thấy header tại trang {page_num}")
                            continue
                        
                        # Thêm dòng dữ liệu
                        if header_found and re.match(r'^\d+\s+', line):
                            # Tách dữ liệu bằng 2+ khoảng trắng
                            cols = re.split(r'\s{2,}', line)
                            if len(cols) >= 3:  # Ít nhất có STT, SBD, Họ tên
                                rows.append(cols)
    
    return header, rows


def save_to_csv(header: List[str], rows: List[List[str]], output_path: str):
    """
    Lưu dữ liệu vào file CSV
    
    Args:
        header: Danh sách tên cột
        rows: Danh sách các dòng dữ liệu
        output_path: Đường dẫn file CSV đầu ra
    """
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        
        # Ghi header
        writer.writerow(header)
        
        # Ghi dữ liệu
        for row in rows:
            writer.writerow(row)
    
    print(f"✅ Đã lưu {len(rows)} dòng dữ liệu vào {os.path.basename(output_path)}")


def main():
    """Hàm chính"""
    # Cấu hình
    PDF_FILE = "danh_sach_trung_tuyen_20250822.pdf"
    OUTPUT_CSV = "danh_sach_trung_tuyen_converted.csv"
    
    # Đường dẫn đầy đủ
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(script_dir, PDF_FILE)
    output_path = os.path.join(script_dir, OUTPUT_CSV)
    
    print("=" * 70)
    print("CHUYỂN ĐỔI DANH SÁCH TRÚNG TUYỂN TỪ PDF SANG CSV")
    print("=" * 70)
    
    # Kiểm tra file tồn tại
    if not os.path.exists(pdf_path):
        print(f"❌ Không tìm thấy file: {PDF_FILE}")
        print(f"   Đường dẫn: {pdf_path}")
        return
    
    try:
        # Trích xuất dữ liệu
        print(f"🔄 Đang đọc file: {PDF_FILE}")
        header, rows = extract_table_data(pdf_path)
        
        if not header:
            print("❌ Không tìm thấy header trong file PDF")
            return
        
        if not rows:
            print("⚠️  Không tìm thấy dữ liệu trong file PDF")
            return
        
        print(f"📊 Số cột: {len(header)}")
        print(f"📊 Cột: {', '.join(header)}")
        print(f"📊 Số dòng dữ liệu: {len(rows)}")
        
        # Lưu vào CSV
        save_to_csv(header, rows, output_path)
        
        print(f"📁 File đầu ra: {output_path}")
        print("=" * 70)
        
    except Exception as e:
        print(f"❌ Lỗi: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
