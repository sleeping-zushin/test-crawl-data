# -*- coding: utf-8 -*-
import requests
from bs4 import BeautifulSoup
import csv
import re
import time

BASE_URL = "https://ts.ump.edu.vn/YDS_THPT2025-nbg.php"

# Danh sách mã ngành, có thể mở rộng nếu cần
MA_NGANH_LIST = [
	"7720110", # Y học dự phòng
	"7720101", # Y khoa
	"7720115", # Y học cổ truyền
	"7720201", # Dược học
	"7720301", # Điều dưỡng
	"7720601", # Kỹ thuật xét nghiệm y học
	"7720501", # Răng - Hàm - Mặt
	"7720602", # Kỹ thuật hình ảnh y học
	"7720701", # Y tế công cộng
	# Thêm mã ngành khác nếu cần
]

def get_total_records(soup):
	# Tìm tổng số bản ghi (Records 1 to 115 of 115)
	rec_text = soup.get_text()
	m = re.search(r"Records \d+ to (\d+) of (\d+)", rec_text)
	if m:
		return int(m.group(2))
	return None

def parse_table(soup):
	table = soup.find("table")
	if not table:
		return [], []
	rows = table.find_all("tr")
	data = []
	headers = [th.get_text(strip=True) for th in rows[0].find_all(["th", "td"])]
	for row in rows[1:]:
		cols = [td.get_text(strip=True) for td in row.find_all("td")]
		if cols and len(cols) == len(headers):
			data.append(cols)
	return headers, data

def crawl_nganh(ma_nganh, writer):
	print(f"Đang crawl ngành {ma_nganh}...")
	page = 1
	total_records = None
	first = True
	while True:
		params = {"nganh": ma_nganh, "submit": "Xem", "page": page}
		resp = requests.get(BASE_URL, params=params)
		resp.encoding = "utf-8"
		soup = BeautifulSoup(resp.text, "html.parser")
		if first:
			total_records = get_total_records(soup)
			headers, data = parse_table(soup)
			if headers:
				writer.writerow(["Mã ngành"] + headers)
			first = False
		else:
			_, data = parse_table(soup)
		if not data:
			break
		for row in data:
			writer.writerow([ma_nganh] + row)
		# Kiểm tra có trang tiếp theo không
		if total_records and page * len(data) >= total_records:
			break
		page += 1
		time.sleep(0.5) # tránh bị chặn

def main():
	with open("diemthi_dh_y_duoc.csv", "w", encoding="utf-8", newline="") as f:
		writer = csv.writer(f)
		for ma_nganh in MA_NGANH_LIST:
			try:
				crawl_nganh(ma_nganh, writer)
			except Exception as e:
				print(f"Lỗi crawl ngành {ma_nganh}: {e}")

if __name__ == "__main__":
	main()
