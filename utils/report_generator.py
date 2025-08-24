# restaurant_billing/utils/report_generator.py
import csv
import json
from fpdf import FPDF
import os
from datetime import datetime, timedelta

class ReportGenerator:
    def __init__(self, cursor):
        self.cursor = cursor
    
    def generate_daily_report(self, date=None):
        """Generate daily sales report"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # Get sales data
        sales_data = self.get_daily_sales_data(date)
        
        # Generate reports
        self.export_daily_report_to_pdf(sales_data, date)
        self.export_daily_report_to_csv(sales_data, date)
        self.export_daily_report_to_json(sales_data, date)
        
        return sales_data
    
    def generate_weekly_report(self, start_date=None, end_date=None):
        """Generate weekly sales report"""
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        # Get sales data
        sales_data = self.get_weekly_sales_data(start_date, end_date)
        
        # Generate reports
        self.export_weekly_report_to_pdf(sales_data, start_date, end_date)
        self.export_weekly_report_to_csv(sales_data, start_date, end_date)
        self.export_weekly_report_to_json(sales_data, start_date, end_date)
        
        return sales_data
    
    def generate_monthly_report(self, year=None, month=None):
        """Generate monthly sales report"""
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
        
        # Get sales data
        sales_data = self.get_monthly_sales_data(year, month)
        
        # Generate reports
        self.export_monthly_report_to_pdf(sales_data, year, month)
        self.export_monthly_report_to_csv(sales_data, year, month)
        self.export_monthly_report_to_json(sales_data, year, month)
        
        return sales_data
    
    def get_daily_sales_data(self, date):
        """Get daily sales data"""
        from .db_utils import get_daily_sales, get_most_sold_items
        
        start_date = f"{date} 00:00:00"
        end_date = f"{date} 23:59:59"
        
        total_orders, total_revenue = get_daily_sales(self.cursor, date)
        most_sold_items = get_most_sold_items(self.cursor, start_date, end_date)
        
        return {
            "date": date,
            "total_orders": total_orders or 0,
            "total_revenue": total_revenue or 0,
            "most_sold_items": most_sold_items
        }
    
    def get_weekly_sales_data(self, start_date, end_date):
        """Get weekly sales data"""
        from .db_utils import get_weekly_sales, get_most_sold_items
        
        total_orders, total_revenue = get_weekly_sales(self.cursor, start_date, end_date)
        most_sold_items = get_most_sold_items(self.cursor, f"{start_date} 00:00:00", f"{end_date} 23:59:59")
        
        return {
            "start_date": start_date,
            "end_date": end_date,
            "total_orders": total_orders or 0,
            "total_revenue": total_revenue or 0,
            "most_sold_items": most_sold_items
        }
    
    def get_monthly_sales_data(self, year, month):
        """Get monthly sales data"""
        from .db_utils import get_monthly_sales, get_most_sold_items
        
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
        
        start_date = f"{year}-{month:02d}-01 00:00:00"
        end_date = f"{next_year}-{next_month:02d}-01 00:00:00"
        
        total_orders, total_revenue = get_monthly_sales(self.cursor, year, month)
        most_sold_items = get_most_sold_items(self.cursor, start_date, end_date)
        
        return {
            "year": year,
            "month": month,
            "total_orders": total_orders or 0,
            "total_revenue": total_revenue or 0,
            "most_sold_items": most_sold_items
        }
    
    def export_daily_report_to_pdf(self, sales_data, date):
        """Export daily report to PDF"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        pdf = FPDF()
        pdf.add_page()
        
        # Set font
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, f"Daily Sales Report - {date}", 0, 1, 'C')
        pdf.ln(10)
        
        # Summary
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, f"Total Orders: {sales_data['total_orders']}", 0, 1)
        pdf.cell(0, 10, f"Total Revenue: ${sales_data['total_revenue']:.2f}", 0, 1)
        pdf.ln(10)
        
        # Most sold items
        if sales_data['most_sold_items']:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, "Most Sold Items", 0, 1)
            pdf.set_font("Arial", '', 12)
            
            for i, item in enumerate(sales_data['most_sold_items'], 1):
                pdf.cell(0, 10, f"{i}. {item[0]} - Sold: {item[2]}, Revenue: ${item[3]:.2f}", 0, 1)
        
        # Save PDF
        pdf_filename = f"daily_report_{date}.pdf"
        pdf_path = os.path.join(reports_dir, pdf_filename)
        pdf.output(pdf_path)
    
    def export_daily_report_to_csv(self, sales_data, date):
        """Export daily report to CSV"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        csv_filename = f"daily_report_{date}.csv"
        csv_path = os.path.join(reports_dir, csv_filename)
        
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Daily Sales Report", date])
            writer.writerow(["Total Orders", sales_data['total_orders']])
            writer.writerow(["Total Revenue", f"${sales_data['total_revenue']:.2f}"])
            writer.writerow([])
            writer.writerow(["Most Sold Items"])
            writer.writerow(["Item", "Category", "Quantity", "Revenue"])
            
            for item in sales_data['most_sold_items']:
                writer.writerow([item[0], item[1], item[2], f"${item[3]:.2f}"])
    
    def export_daily_report_to_json(self, sales_data, date):
        """Export daily report to JSON"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        json_filename = f"daily_report_{date}.json"
        json_path = os.path.join(reports_dir, json_filename)
        
        with open(json_path, 'w') as f:
            json.dump(sales_data, f, indent=4, default=str)
    
    def export_weekly_report_to_pdf(self, sales_data, start_date, end_date):
        """Export weekly report to PDF"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        pdf = FPDF()
        pdf.add_page()
        
        # Set font
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, f"Weekly Sales Report - {start_date} to {end_date}", 0, 1, 'C')
        pdf.ln(10)
        
        # Summary
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, f"Total Orders: {sales_data['total_orders']}", 0, 1)
        pdf.cell(0, 10, f"Total Revenue: ${sales_data['total_revenue']:.2f}", 0, 1)
        pdf.ln(10)
        
        # Most sold items
        if sales_data['most_sold_items']:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, "Most Sold Items", 0, 1)
            pdf.set_font("Arial", '', 12)
            
            for i, item in enumerate(sales_data['most_sold_items'], 1):
                pdf.cell(0, 10, f"{i}. {item[0]} - Sold: {item[2]}, Revenue: ${item[3]:.2f}", 0, 1)
        
        # Save PDF
        pdf_filename = f"weekly_report_{start_date}to{end_date}.pdf"
        pdf_path = os.path.join(reports_dir, pdf_filename)
        pdf.output(pdf_path)
    
    def export_weekly_report_to_csv(self, sales_data, start_date, end_date):
        """Export weekly report to CSV"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        csv_filename = f"weekly_report_{start_date}to{end_date}.csv"
        csv_path = os.path.join(reports_dir, csv_filename)
        
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Weekly Sales Report", f"{start_date} to {end_date}"])
            writer.writerow(["Total Orders", sales_data['total_orders']])
            writer.writerow(["Total Revenue", f"${sales_data['total_revenue']:.2f}"])
            writer.writerow([])
            writer.writerow(["Most Sold Items"])
            writer.writerow(["Item", "Category", "Quantity", "Revenue"])
            
            for item in sales_data['most_sold_items']:
                writer.writerow([item[0], item[1], item[2], f"${item[3]:.2f}"])
    
    def export_weekly_report_to_json(self, sales_data, start_date, end_date):
        """Export weekly report to JSON"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        json_filename = f"weekly_report_{start_date}to{end_date}.json"
        json_path = os.path.join(reports_dir, json_filename)
        
        with open(json_path, 'w') as f:
            json.dump(sales_data, f, indent=4, default=str)
    
    def export_monthly_report_to_pdf(self, sales_data, year, month):
        """Export monthly report to PDF"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        month_name = datetime(year, month, 1).strftime('%B')
        
        pdf = FPDF()
        pdf.add_page()
        
        # Set font
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, f"Monthly Sales Report - {month_name} {year}", 0, 1, 'C')
        pdf.ln(10)
        
        # Summary
        pdf.set_font("Arial", '', 12)
        pdf.cell(0, 10, f"Total Orders: {sales_data['total_orders']}", 0, 1)
        pdf.cell(0, 10, f"Total Revenue: ${sales_data['total_revenue']:.2f}", 0, 1)
        pdf.ln(10)
        
        # Most sold items
        if sales_data['most_sold_items']:
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, "Most Sold Items", 0, 1)
            pdf.set_font("Arial", '', 12)
            
            for i, item in enumerate(sales_data['most_sold_items'], 1):
                pdf.cell(0, 10, f"{i}. {item[0]} - Sold: {item[2]}, Revenue: ${item[3]:.2f}", 0, 1)
        
        # Save PDF
        pdf_filename = f"monthly_report_{year}_{month:02d}.pdf"
        pdf_path = os.path.join(reports_dir, pdf_filename)
        pdf.output(pdf_path)
    
    def export_monthly_report_to_csv(self, sales_data, year, month):
        """Export monthly report to CSV"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        month_name = datetime(year, month, 1).strftime('%B')
        
        csv_filename = f"monthly_report_{year}_{month:02d}.csv"
        csv_path = os.path.join(reports_dir, csv_filename)
        
        with open(csv_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Monthly Sales Report", f"{month_name} {year}"])
            writer.writerow(["Total Orders", sales_data['total_orders']])
            writer.writerow(["Total Revenue", f"${sales_data['total_revenue']:.2f}"])
            writer.writerow([])
            writer.writerow(["Most Sold Items"])
            writer.writerow(["Item", "Category", "Quantity", "Revenue"])
            
            for item in sales_data['most_sold_items']:
                writer.writerow([item[0], item[1], item[2], f"${item[3]:.2f}"])
    
    def export_monthly_report_to_json(self, sales_data, year, month):
        """Export monthly report to JSON"""
        # Create reports directory if it doesn't exist
        reports_dir = os.path.join('data', 'reports')
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
        
        json_filename = f"monthly_report_{year}_{month:02d}.json"
        json_path = os.path.join(reports_dir, json_filename)
        
        with open(json_path, 'w') as f:
            json.dump(sales_data, f, indent=4, default=str)