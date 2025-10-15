"""
Configuration file for Financial Transaction Tracker
"""

# Default file paths
DEFAULT_CREDENTIALS_PATH = 'credentials.json'
DEFAULT_OUTPUT_FILE = 'financial_report.xlsx'
DEFAULT_TRANSACTIONS_FILE = 'transactions.json'
DEFAULT_CATEGORIES_FILE = 'categories.json'

# Default column names
DEFAULT_DATE_COLUMN = 'date'
DEFAULT_DESCRIPTION_COLUMN = 'description'
DEFAULT_AMOUNT_COLUMN = 'amount'
DEFAULT_CATEGORY_COLUMN = 'category'

# Google Sheets settings
DEFAULT_SPREADSHEET_TITLE = 'Financial Tracker'
GOOGLE_SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

# Categorization settings
MIN_CONFIDENCE_THRESHOLD = 0.7

# Display settings
CURRENCY_SYMBOL = '$'
DATE_FORMAT = '%Y-%m-%d'
