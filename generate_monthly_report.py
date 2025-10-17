#!/usr/bin/env python3
"""
Main script to generate Organogenesis monthly reports
Orchestrates Toggl data collection, PDF parsing, and Notion reporting
"""

import os
import sys
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, will use system environment variables

from toggl_integration import TogglClient
from pdf_parser import PDFEstimateParser, CSVEstimateParser
from notion_integration import NotionClient
from report_generator import ReportGenerator


class MonthlyReportOrchestrator:
    """Orchestrates the monthly report generation process"""
    
    def __init__(
        self,
        toggl_token: str,
        notion_token: str,
        notion_parent_page_id: str,
        notion_database_id: Optional[str] = None
    ):
        """
        Initialize orchestrator
        
        Args:
            toggl_token: Toggl API token
            notion_token: Notion API token
            notion_parent_page_id: Notion parent page ID
            notion_database_id: Optional existing Notion database ID
        """
        self.toggl_client = TogglClient(toggl_token)
        self.notion_client = NotionClient(notion_token)
        self.report_generator = ReportGenerator()
        self.notion_parent_page_id = notion_parent_page_id
        self.notion_database_id = notion_database_id
    
    def get_previous_month(self) -> tuple[int, int]:
        """
        Get previous month's year and month
        
        Returns:
            Tuple of (year, month)
        """
        today = datetime.now()
        first_of_month = today.replace(day=1)
        last_of_previous = first_of_month - timedelta(days=1)
        return last_of_previous.year, last_of_previous.month
    
    def collect_toggl_data(self, year: int, month: int) -> dict:
        """
        Collect Toggl time entries for Organogenesis projects
        
        Args:
            year: Year
            month: Month
            
        Returns:
            Dictionary of project name -> actual hours
        """
        print(f"\n📊 Fetching Toggl data for {year}-{month:02d}...")
        
        try:
            actual_hours = self.toggl_client.get_organogenesis_monthly_report(year, month)
            print(f"✅ Found {len(actual_hours)} projects with time entries")
            
            for project, hours in sorted(actual_hours.items()):
                print(f"   • {project}: {hours:.2f}h")
            
            return actual_hours
        except Exception as e:
            print(f"❌ Error collecting Toggl data: {e}")
            return {}
    
    def parse_estimates(self, file_path: str) -> dict:
        """
        Parse estimated hours from PDF or CSV
        
        Args:
            file_path: Path to estimates file
            
        Returns:
            Dictionary of project name -> estimated hours
        """
        print(f"\n📄 Parsing estimates from {file_path}...")
        
        path = Path(file_path)
        if not path.exists():
            print(f"❌ File not found: {file_path}")
            return {}
        
        try:
            if path.suffix.lower() == '.pdf':
                parser = PDFEstimateParser(file_path)
                estimates = parser.parse_estimates()
            elif path.suffix.lower() == '.csv':
                parser = CSVEstimateParser(file_path)
                estimates = parser.parse_estimates()
            else:
                print(f"❌ Unsupported file format: {path.suffix}")
                return {}
            
            print(f"✅ Parsed {len(estimates)} project estimates")
            
            for project, hours in sorted(estimates.items()):
                print(f"   • {project}: {hours:.2f}h")
            
            return estimates
        except Exception as e:
            print(f"❌ Error parsing estimates: {e}")
            return {}
    
    def generate_comparison_report(
        self,
        actual_hours: dict,
        estimated_hours: dict,
        month: datetime
    ) -> tuple[list, dict]:
        """
        Generate comparison report
        
        Args:
            actual_hours: Dictionary of actual hours
            estimated_hours: Dictionary of estimated hours
            month: Report month
            
        Returns:
            Tuple of (report_data, summary)
        """
        print(f"\n📈 Generating variance report...")
        
        report_data = self.report_generator.compare_hours(actual_hours, estimated_hours)
        summary = self.report_generator.calculate_summary(report_data)
        
        print(f"✅ Report generated with {summary['project_count']} projects")
        print(f"   Total Estimated: {summary['total_estimated']:.2f}h")
        print(f"   Total Actual: {summary['total_actual']:.2f}h")
        print(f"   Variance: {summary['overall_variance']:+.1f}%")
        
        return report_data, summary
    
    def create_or_get_database(self) -> Optional[str]:
        """
        Create or retrieve Notion database
        
        Returns:
            Database ID or None
        """
        if self.notion_database_id:
            print(f"\n📚 Using existing database: {self.notion_database_id}")
            return self.notion_database_id
        
        print(f"\n📚 Creating new Notion database...")
        
        db_id = self.notion_client.create_database(
            self.notion_parent_page_id,
            "Organogenesis Projects"
        )
        
        if db_id:
            print(f"✅ Database created: {db_id}")
            self.notion_database_id = db_id
        else:
            print(f"❌ Failed to create database")
        
        return db_id
    
    def save_to_notion(
        self,
        report_data: list,
        summary: dict,
        month: datetime
    ) -> bool:
        """
        Save report to Notion
        
        Args:
            report_data: Report data
            summary: Summary statistics
            month: Report month
            
        Returns:
            True if successful
        """
        print(f"\n💾 Saving to Notion...")
        
        # Create or get database
        db_id = self.create_or_get_database()
        if not db_id:
            return False
        
        # Add project entries to database
        print(f"   Adding {len(report_data)} project entries...")
        success_count = 0
        
        for project in report_data:
            page_id = self.notion_client.add_project_entry(
                database_id=db_id,
                project_name=project['project_name'],
                estimated_hours=project['estimated_hours'],
                actual_hours=project['actual_hours'],
                month=month
            )
            
            if page_id:
                success_count += 1
        
        print(f"✅ Added {success_count}/{len(report_data)} projects to database")
        
        # Create monthly report page
        print(f"   Creating monthly report page...")
        page_id = self.notion_client.create_monthly_report_page(
            parent_page_id=self.notion_parent_page_id,
            month=month,
            report_data=report_data,
            summary=summary
        )
        
        if page_id:
            print(f"✅ Monthly report page created: {page_id}")
            return True
        else:
            print(f"❌ Failed to create report page")
            return False
    
    def save_local_report(
        self,
        report_data: list,
        month: datetime,
        output_dir: str = "reports"
    ):
        """
        Save report to local files
        
        Args:
            report_data: Report data
            month: Report month
            output_dir: Output directory
        """
        print(f"\n💾 Saving local reports...")
        
        # Create output directory
        Path(output_dir).mkdir(exist_ok=True)
        
        month_str = month.strftime("%Y-%m")
        
        # Save text report
        text_path = f"{output_dir}/organogenesis_report_{month_str}.txt"
        self.report_generator.save_report(text_path, month, format='text', report_data=report_data)
        
        # Save JSON report
        json_path = f"{output_dir}/organogenesis_report_{month_str}.json"
        self.report_generator.save_report(json_path, month, format='json', report_data=report_data)
        
        print(f"✅ Reports saved to {output_dir}/")
    
    def run(
        self,
        estimates_file: str,
        year: Optional[int] = None,
        month: Optional[int] = None,
        save_local: bool = True,
        save_notion: bool = True
    ) -> bool:
        """
        Run the full report generation process
        
        Args:
            estimates_file: Path to estimates file (PDF or CSV)
            year: Optional year (defaults to previous month)
            month: Optional month (defaults to previous month)
            save_local: Whether to save local reports
            save_notion: Whether to save to Notion
            
        Returns:
            True if successful
        """
        print("=" * 80)
        print("🚀 ORGANOGENESIS MONTHLY REPORT GENERATOR")
        print("=" * 80)
        
        # Determine month
        if year is None or month is None:
            year, month = self.get_previous_month()
        
        report_month = datetime(year, month, 1)
        print(f"📅 Report Period: {report_month.strftime('%B %Y')}")
        
        # Step 1: Collect Toggl data
        actual_hours = self.collect_toggl_data(year, month)
        if not actual_hours:
            print("\n⚠️  Warning: No Toggl data found. Continuing with estimates only...")
        
        # Step 2: Parse estimates
        estimated_hours = self.parse_estimates(estimates_file)
        if not estimated_hours:
            print("\n❌ Error: No estimates found. Cannot generate report.")
            return False
        
        # Step 3: Generate comparison report
        report_data, summary = self.generate_comparison_report(
            actual_hours,
            estimated_hours,
            report_month
        )
        
        # Step 4: Save reports
        success = True
        
        if save_local:
            try:
                self.save_local_report(report_data, report_month)
            except Exception as e:
                print(f"❌ Error saving local report: {e}")
                success = False
        
        if save_notion:
            try:
                if not self.save_to_notion(report_data, summary, report_month):
                    success = False
            except Exception as e:
                print(f"❌ Error saving to Notion: {e}")
                success = False
        
        # Print summary
        print("\n" + "=" * 80)
        if success:
            print("✅ REPORT GENERATION COMPLETE")
        else:
            print("⚠️  REPORT GENERATION COMPLETED WITH ERRORS")
        print("=" * 80)
        
        # Print text report
        print("\n" + self.report_generator.generate_text_report(report_month, report_data))
        
        return success


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Generate Organogenesis monthly time tracking reports'
    )
    
    parser.add_argument(
        'estimates_file',
        help='Path to estimates file (PDF or CSV)'
    )
    
    parser.add_argument(
        '--year',
        type=int,
        help='Year for report (defaults to previous month)'
    )
    
    parser.add_argument(
        '--month',
        type=int,
        help='Month for report (1-12, defaults to previous month)'
    )
    
    parser.add_argument(
        '--no-local',
        action='store_true',
        help='Skip saving local report files'
    )
    
    parser.add_argument(
        '--no-notion',
        action='store_true',
        help='Skip saving to Notion'
    )
    
    parser.add_argument(
        '--notion-database-id',
        help='Existing Notion database ID (optional)'
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    toggl_token = os.getenv('TOGGL_API_TOKEN')
    notion_token = os.getenv('NOTION_API_TOKEN')
    notion_parent_page_id = os.getenv('NOTION_PARENT_PAGE_ID')
    
    # Validate required environment variables
    missing_vars = []
    if not toggl_token:
        missing_vars.append('TOGGL_API_TOKEN')
    if not notion_token and not args.no_notion:
        missing_vars.append('NOTION_API_TOKEN')
    if not notion_parent_page_id and not args.no_notion:
        missing_vars.append('NOTION_PARENT_PAGE_ID')
    
    if missing_vars:
        print(f"❌ Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("\nPlease set these environment variables or create a .env file.")
        sys.exit(1)
    
    # Create orchestrator
    orchestrator = MonthlyReportOrchestrator(
        toggl_token=toggl_token,
        notion_token=notion_token,
        notion_parent_page_id=notion_parent_page_id,
        notion_database_id=args.notion_database_id
    )
    
    # Run report generation
    success = orchestrator.run(
        estimates_file=args.estimates_file,
        year=args.year,
        month=args.month,
        save_local=not args.no_local,
        save_notion=not args.no_notion
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
