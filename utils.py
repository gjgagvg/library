# -*- coding: utf-8 -*-
import csv
import os
from datetime import datetime


def export_to_csv(data, headers, filepath):
    with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in data:
            writer.writerow(row)
    return True


def format_date(date_str):
    if not date_str:
        return '-'
    return str(date_str)


def get_today_str():
    return datetime.now().strftime('%Y-%m-%d')
