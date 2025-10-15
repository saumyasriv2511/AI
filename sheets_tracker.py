"""
Google Sheets Tracker Module
Integrates with Google Sheets to track spending and create reports
"""

import gspread
from google.oauth2.service_account import Credentials
from typing import List, Dict, Optional
from datetime import datetime
import pandas as pd
from collections import defaultdict


class SheetsTracker:
    """
    Class to integrate with Google Sheets for transaction tracking
    """
    
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    def __init__(self, credentials_file: Optional[str] = None):
        """
        Initialize Google Sheets tracker
        
        Args:
            credentials_file: Path to Google service account credentials JSON
        """
        self.credentials_file = credentials_file
        self.client = None
        self.spreadsheet = None
        
        if credentials_file:
            self._authenticate()
    
    def _authenticate(self):
        """
        Authenticate with Google Sheets API
        """
        try:
            creds = Credentials.from_service_account_file(
                self.credentials_file, 
                scopes=self.SCOPES
            )
            self.client = gspread.authorize(creds)
            print("✓ Successfully authenticated with Google Sheets")
        except Exception as e:
            print(f"✗ Authentication failed: {str(e)}")
            raise
    
    def create_spreadsheet(self, title: str, share_email: Optional[str] = None) -> str:
        """
        Create a new Google Spreadsheet
        
        Args:
            title: Title of the spreadsheet
            share_email: Optional email to share the spreadsheet with
            
        Returns:
            Spreadsheet URL
        """
        if not self.client:
            raise Exception("Not authenticated. Please provide credentials.")
        
        try:
            self.spreadsheet = self.client.create(title)
            
            if share_email:
                self.spreadsheet.share(share_email, perm_type='user', role='writer')
                print(f"✓ Shared spreadsheet with {share_email}")
            
            url = f"https://docs.google.com/spreadsheets/d/{self.spreadsheet.id}"
            print(f"✓ Created spreadsheet: {title}")
            print(f"  URL: {url}")
            return url
            
        except Exception as e:
            print(f"✗ Error creating spreadsheet: {str(e)}")
            raise
    
    def open_spreadsheet(self, spreadsheet_id: str):
        """
        Open an existing spreadsheet
        
        Args:
            spreadsheet_id: ID of the spreadsheet to open
        """
        if not self.client:
            raise Exception("Not authenticated. Please provide credentials.")
        
        try:
            self.spreadsheet = self.client.open_by_key(spreadsheet_id)
            print(f"✓ Opened spreadsheet: {self.spreadsheet.title}")
        except Exception as e:
            print(f"✗ Error opening spreadsheet: {str(e)}")
            raise
    
    def upload_transactions(self, transactions: List[Dict], worksheet_name: str = "Transactions"):
        """
        Upload transactions to a worksheet
        
        Args:
            transactions: List of transaction dictionaries
            worksheet_name: Name of the worksheet
        """
        if not self.spreadsheet:
            raise Exception("No spreadsheet opened. Create or open a spreadsheet first.")
        
        try:
            # Try to get existing worksheet or create new one
            try:
                worksheet = self.spreadsheet.worksheet(worksheet_name)
                worksheet.clear()
            except gspread.exceptions.WorksheetNotFound:
                worksheet = self.spreadsheet.add_worksheet(
                    title=worksheet_name,
                    rows=len(transactions) + 100,
                    cols=10
                )
            
            # Prepare data
            if not transactions:
                print("No transactions to upload")
                return
            
            # Create headers
            headers = ['ID', 'Date', 'Description', 'Amount', 'Category']
            
            # Create rows
            rows = [headers]
            for transaction in transactions:
                rows.append([
                    transaction.get('id', ''),
                    transaction.get('date', ''),
                    transaction.get('description', ''),
                    transaction.get('amount', 0),
                    transaction.get('category', 'Uncategorized')
                ])
            
            # Upload to sheet
            worksheet.update('A1', rows)
            
            # Format header row
            worksheet.format('A1:E1', {
                'textFormat': {'bold': True},
                'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8}
            })
            
            print(f"✓ Uploaded {len(transactions)} transactions to '{worksheet_name}'")
            
        except Exception as e:
            print(f"✗ Error uploading transactions: {str(e)}")
            raise
    
    def create_summary_sheet(self, transactions: List[Dict], 
                            worksheet_name: str = "Summary"):
        """
        Create a summary sheet with spending analytics
        
        Args:
            transactions: List of categorized transactions
            worksheet_name: Name of the summary worksheet
        """
        if not self.spreadsheet:
            raise Exception("No spreadsheet opened. Create or open a spreadsheet first.")
        
        try:
            # Try to get existing worksheet or create new one
            try:
                worksheet = self.spreadsheet.worksheet(worksheet_name)
                worksheet.clear()
            except gspread.exceptions.WorksheetNotFound:
                worksheet = self.spreadsheet.add_worksheet(
                    title=worksheet_name,
                    rows=100,
                    cols=10
                )
            
            # Calculate summaries
            total_income = sum(t['amount'] for t in transactions if t['amount'] > 0)
            total_expenses = sum(abs(t['amount']) for t in transactions if t['amount'] < 0)
            net_savings = total_income - total_expenses
            
            # Calculate by category
            spending_by_category = defaultdict(float)
            income_by_category = defaultdict(float)
            
            for transaction in transactions:
                category = transaction.get('category', 'Uncategorized')
                amount = transaction.get('amount', 0)
                
                if amount < 0:
                    spending_by_category[category] += abs(amount)
                else:
                    income_by_category[category] += amount
            
            # Prepare summary data
            rows = [
                ['Financial Summary'],
                [''],
                ['Overall Statistics'],
                ['Total Income', f'${total_income:.2f}'],
                ['Total Expenses', f'${total_expenses:.2f}'],
                ['Net Savings', f'${net_savings:.2f}'],
                [''],
                ['Spending by Category'],
                ['Category', 'Amount']
            ]
            
            # Add spending by category
            for category, amount in sorted(spending_by_category.items(), 
                                          key=lambda x: x[1], reverse=True):
                rows.append([category, f'${amount:.2f}'])
            
            rows.append([''])
            rows.append(['Income by Category'])
            rows.append(['Category', 'Amount'])
            
            # Add income by category
            for category, amount in sorted(income_by_category.items(), 
                                          key=lambda x: x[1], reverse=True):
                rows.append([category, f'${amount:.2f}'])
            
            # Upload to sheet
            worksheet.update('A1', rows)
            
            # Format title
            worksheet.format('A1', {
                'textFormat': {'bold': True, 'fontSize': 14},
            })
            
            # Format section headers
            worksheet.format('A3', {'textFormat': {'bold': True}})
            worksheet.format('A8', {'textFormat': {'bold': True}})
            
            print(f"✓ Created summary sheet '{worksheet_name}'")
            
        except Exception as e:
            print(f"✗ Error creating summary sheet: {str(e)}")
            raise
    
    def create_monthly_breakdown(self, transactions: List[Dict],
                                worksheet_name: str = "Monthly Breakdown"):
        """
        Create a monthly breakdown of spending
        
        Args:
            transactions: List of categorized transactions
            worksheet_name: Name of the worksheet
        """
        if not self.spreadsheet:
            raise Exception("No spreadsheet opened. Create or open a spreadsheet first.")
        
        try:
            # Try to get existing worksheet or create new one
            try:
                worksheet = self.spreadsheet.worksheet(worksheet_name)
                worksheet.clear()
            except gspread.exceptions.WorksheetNotFound:
                worksheet = self.spreadsheet.add_worksheet(
                    title=worksheet_name,
                    rows=100,
                    cols=10
                )
            
            # Group by month
            monthly_data = defaultdict(lambda: {'income': 0, 'expenses': 0})
            
            for transaction in transactions:
                date_str = transaction.get('date', '')
                try:
                    date = datetime.strptime(date_str, '%Y-%m-%d')
                    month_key = date.strftime('%Y-%m')
                except:
                    month_key = 'Unknown'
                
                amount = transaction.get('amount', 0)
                if amount > 0:
                    monthly_data[month_key]['income'] += amount
                else:
                    monthly_data[month_key]['expenses'] += abs(amount)
            
            # Prepare data
            rows = [
                ['Monthly Breakdown'],
                [''],
                ['Month', 'Income', 'Expenses', 'Net Savings']
            ]
            
            for month in sorted(monthly_data.keys(), reverse=True):
                data = monthly_data[month]
                net = data['income'] - data['expenses']
                rows.append([
                    month,
                    f"${data['income']:.2f}",
                    f"${data['expenses']:.2f}",
                    f"${net:.2f}"
                ])
            
            # Upload to sheet
            worksheet.update('A1', rows)
            
            # Format headers
            worksheet.format('A1', {
                'textFormat': {'bold': True, 'fontSize': 14}
            })
            worksheet.format('A3:D3', {
                'textFormat': {'bold': True},
                'backgroundColor': {'red': 0.2, 'green': 0.6, 'blue': 0.8}
            })
            
            print(f"✓ Created monthly breakdown '{worksheet_name}'")
            
        except Exception as e:
            print(f"✗ Error creating monthly breakdown: {str(e)}")
            raise
    
    def get_spreadsheet_url(self) -> str:
        """
        Get the URL of the current spreadsheet
        
        Returns:
            Spreadsheet URL
        """
        if not self.spreadsheet:
            raise Exception("No spreadsheet opened")
        
        return f"https://docs.google.com/spreadsheets/d/{self.spreadsheet.id}"
    
    def export_to_excel(self, transactions: List[Dict], file_path: str):
        """
        Export transactions to Excel file (alternative to Google Sheets)
        
        Args:
            transactions: List of transaction dictionaries
            file_path: Path to save the Excel file
        """
        try:
            df = pd.DataFrame(transactions)
            
            # Reorder columns
            columns = ['id', 'date', 'description', 'amount', 'category']
            df = df[[col for col in columns if col in df.columns]]
            
            # Create Excel writer
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                # Write transactions
                df.to_excel(writer, sheet_name='Transactions', index=False)
                
                # Create summary
                summary_data = {
                    'Metric': ['Total Income', 'Total Expenses', 'Net Savings'],
                    'Amount': [
                        sum(t['amount'] for t in transactions if t['amount'] > 0),
                        sum(abs(t['amount']) for t in transactions if t['amount'] < 0),
                        sum(t['amount'] for t in transactions)
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                
                # Spending by category
                spending = defaultdict(float)
                for t in transactions:
                    if t['amount'] < 0:
                        spending[t.get('category', 'Uncategorized')] += abs(t['amount'])
                
                category_df = pd.DataFrame([
                    {'Category': cat, 'Amount': amt}
                    for cat, amt in sorted(spending.items(), key=lambda x: x[1], reverse=True)
                ])
                category_df.to_excel(writer, sheet_name='By Category', index=False)
            
            print(f"✓ Exported transactions to {file_path}")
            
        except Exception as e:
            print(f"✗ Error exporting to Excel: {str(e)}")
            raise
