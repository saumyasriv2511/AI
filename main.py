#!/usr/bin/env python3
"""
Financial Transaction Tracker - Main Application
Upload transactions, categorize expenses, and track spending in Google Sheets
"""

import argparse
import os
import sys
from transaction_uploader import TransactionUploader
from expense_categorizer import ExpenseCategorizer
from sheets_tracker import SheetsTracker


def main():
    parser = argparse.ArgumentParser(
        description='Upload transactions, categorize expenses, and track spending in sheets'
    )
    
    # Input options
    parser.add_argument('input_file', help='Path to transaction file (CSV or Excel)')
    parser.add_argument('--format', choices=['csv', 'excel'], default='csv',
                       help='Input file format (default: csv)')
    
    # Column mapping
    parser.add_argument('--date-column', default='date',
                       help='Name of date column (default: date)')
    parser.add_argument('--description-column', default='description',
                       help='Name of description column (default: description)')
    parser.add_argument('--amount-column', default='amount',
                       help='Name of amount column (default: amount)')
    parser.add_argument('--category-column', default=None,
                       help='Name of existing category column (optional)')
    
    # Categorization options
    parser.add_argument('--custom-categories', default=None,
                       help='Path to custom categories JSON file')
    
    # Output options
    parser.add_argument('--output', choices=['google-sheets', 'excel', 'both'],
                       default='excel',
                       help='Output format (default: excel)')
    parser.add_argument('--output-file', default='financial_report.xlsx',
                       help='Output Excel file path (default: financial_report.xlsx)')
    
    # Google Sheets options
    parser.add_argument('--credentials', default=None,
                       help='Path to Google service account credentials JSON')
    parser.add_argument('--spreadsheet-id', default=None,
                       help='Existing Google Spreadsheet ID (optional)')
    parser.add_argument('--spreadsheet-title', default='Financial Tracker',
                       help='Title for new spreadsheet (default: Financial Tracker)')
    parser.add_argument('--share-email', default=None,
                       help='Email to share the spreadsheet with')
    
    # Save/load options
    parser.add_argument('--save-transactions', default=None,
                       help='Save processed transactions to JSON file')
    parser.add_argument('--save-categories', default=None,
                       help='Save category configuration to JSON file')
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input_file):
        print(f"✗ Error: Input file '{args.input_file}' not found")
        sys.exit(1)
    
    print("=" * 60)
    print("  Financial Transaction Tracker")
    print("=" * 60)
    print()
    
    # Step 1: Upload transactions
    print("📂 Step 1: Uploading transactions...")
    print("-" * 60)
    uploader = TransactionUploader()
    
    try:
        if args.format == 'csv':
            transactions = uploader.upload_csv(
                args.input_file,
                date_column=args.date_column,
                description_column=args.description_column,
                amount_column=args.amount_column,
                category_column=args.category_column
            )
        else:  # excel
            transactions = uploader.upload_excel(
                args.input_file,
                date_column=args.date_column,
                description_column=args.description_column,
                amount_column=args.amount_column,
                category_column=args.category_column
            )
    except Exception as e:
        print(f"✗ Failed to upload transactions: {str(e)}")
        sys.exit(1)
    
    print()
    
    # Step 2: Categorize expenses
    print("🏷️  Step 2: Categorizing expenses...")
    print("-" * 60)
    categorizer = ExpenseCategorizer()
    
    # Load custom categories if provided
    if args.custom_categories:
        if os.path.exists(args.custom_categories):
            categorizer.load_categories(args.custom_categories)
        else:
            print(f"⚠️  Warning: Custom categories file not found: {args.custom_categories}")
    
    try:
        transactions = categorizer.categorize_transactions(transactions)
    except Exception as e:
        print(f"✗ Failed to categorize transactions: {str(e)}")
        sys.exit(1)
    
    print()
    
    # Calculate summary statistics
    total_income = sum(t['amount'] for t in transactions if t['amount'] > 0)
    total_expenses = sum(abs(t['amount']) for t in transactions if t['amount'] < 0)
    net_savings = total_income - total_expenses
    
    print("💰 Financial Summary:")
    print("-" * 60)
    print(f"  Total Income:    ${total_income:,.2f}")
    print(f"  Total Expenses:  ${total_expenses:,.2f}")
    print(f"  Net Savings:     ${net_savings:,.2f}")
    print()
    
    # Step 3: Track in sheets
    print("📊 Step 3: Creating reports...")
    print("-" * 60)
    
    tracker = SheetsTracker(credentials_file=args.credentials)
    
    # Export to Excel
    if args.output in ['excel', 'both']:
        try:
            tracker.export_to_excel(transactions, args.output_file)
        except Exception as e:
            print(f"✗ Failed to export to Excel: {str(e)}")
    
    # Export to Google Sheets
    if args.output in ['google-sheets', 'both']:
        if not args.credentials:
            print("⚠️  Warning: Google Sheets credentials not provided. Skipping Google Sheets export.")
        else:
            try:
                # Create or open spreadsheet
                if args.spreadsheet_id:
                    tracker.open_spreadsheet(args.spreadsheet_id)
                else:
                    url = tracker.create_spreadsheet(
                        args.spreadsheet_title,
                        share_email=args.share_email
                    )
                
                # Upload data
                tracker.upload_transactions(transactions)
                tracker.create_summary_sheet(transactions)
                tracker.create_monthly_breakdown(transactions)
                
                print(f"\n🔗 View your spreadsheet: {tracker.get_spreadsheet_url()}")
                
            except Exception as e:
                print(f"✗ Failed to export to Google Sheets: {str(e)}")
    
    print()
    
    # Save options
    if args.save_transactions:
        uploader.transactions = transactions
        uploader.save_to_json(args.save_transactions)
    
    if args.save_categories:
        categorizer.save_categories(args.save_categories)
    
    print()
    print("=" * 60)
    print("✓ Processing complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
