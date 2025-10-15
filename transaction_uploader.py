"""
Transaction Uploader Module
Handles uploading and parsing transaction files (CSV, Excel, etc.)
"""

import csv
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime
import json


class TransactionUploader:
    """
    Class to handle uploading and parsing financial transactions
    """
    
    def __init__(self):
        self.transactions = []
    
    def upload_csv(self, file_path: str, 
                   date_column: str = 'date',
                   description_column: str = 'description',
                   amount_column: str = 'amount',
                   category_column: Optional[str] = None) -> List[Dict]:
        """
        Upload transactions from a CSV file
        
        Args:
            file_path: Path to the CSV file
            date_column: Name of the date column
            description_column: Name of the description column
            amount_column: Name of the amount column
            category_column: Optional name of the category column
            
        Returns:
            List of transaction dictionaries
        """
        try:
            df = pd.read_csv(file_path)
            
            # Validate required columns
            required_columns = [date_column, description_column, amount_column]
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"Required column '{col}' not found in CSV")
            
            # Parse transactions
            for _, row in df.iterrows():
                transaction = {
                    'date': self._parse_date(row[date_column]),
                    'description': str(row[description_column]).strip(),
                    'amount': float(row[amount_column]),
                    'category': row[category_column] if category_column and category_column in df.columns else 'Uncategorized',
                    'id': len(self.transactions) + 1
                }
                self.transactions.append(transaction)
            
            print(f"✓ Successfully uploaded {len(df)} transactions from {file_path}")
            return self.transactions
            
        except Exception as e:
            print(f"✗ Error uploading CSV: {str(e)}")
            raise
    
    def upload_excel(self, file_path: str,
                     sheet_name: str = 0,
                     date_column: str = 'date',
                     description_column: str = 'description',
                     amount_column: str = 'amount',
                     category_column: Optional[str] = None) -> List[Dict]:
        """
        Upload transactions from an Excel file
        
        Args:
            file_path: Path to the Excel file
            sheet_name: Name or index of the sheet
            date_column: Name of the date column
            description_column: Name of the description column
            amount_column: Name of the amount column
            category_column: Optional name of the category column
            
        Returns:
            List of transaction dictionaries
        """
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # Validate required columns
            required_columns = [date_column, description_column, amount_column]
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"Required column '{col}' not found in Excel")
            
            # Parse transactions
            for _, row in df.iterrows():
                transaction = {
                    'date': self._parse_date(row[date_column]),
                    'description': str(row[description_column]).strip(),
                    'amount': float(row[amount_column]),
                    'category': row[category_column] if category_column and category_column in df.columns else 'Uncategorized',
                    'id': len(self.transactions) + 1
                }
                self.transactions.append(transaction)
            
            print(f"✓ Successfully uploaded {len(df)} transactions from {file_path}")
            return self.transactions
            
        except Exception as e:
            print(f"✗ Error uploading Excel: {str(e)}")
            raise
    
    def _parse_date(self, date_str) -> str:
        """
        Parse date string into standardized format
        
        Args:
            date_str: Date string or datetime object
            
        Returns:
            Formatted date string (YYYY-MM-DD)
        """
        if pd.isna(date_str):
            return datetime.now().strftime('%Y-%m-%d')
        
        if isinstance(date_str, datetime):
            return date_str.strftime('%Y-%m-%d')
        
        # Try common date formats
        date_formats = [
            '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y',
            '%Y/%m/%d', '%m-%d-%Y', '%d-%m-%Y'
        ]
        
        for fmt in date_formats:
            try:
                parsed_date = datetime.strptime(str(date_str), fmt)
                return parsed_date.strftime('%Y-%m-%d')
            except ValueError:
                continue
        
        # If no format works, return as-is
        return str(date_str)
    
    def get_transactions(self) -> List[Dict]:
        """
        Get all uploaded transactions
        
        Returns:
            List of transaction dictionaries
        """
        return self.transactions
    
    def clear_transactions(self):
        """
        Clear all uploaded transactions
        """
        self.transactions = []
    
    def save_to_json(self, file_path: str):
        """
        Save transactions to a JSON file
        
        Args:
            file_path: Path to save the JSON file
        """
        with open(file_path, 'w') as f:
            json.dump(self.transactions, f, indent=2)
        print(f"✓ Transactions saved to {file_path}")
    
    def load_from_json(self, file_path: str) -> List[Dict]:
        """
        Load transactions from a JSON file
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            List of transaction dictionaries
        """
        with open(file_path, 'r') as f:
            self.transactions = json.load(f)
        print(f"✓ Loaded {len(self.transactions)} transactions from {file_path}")
        return self.transactions
