"""
Report Generator Module
Compares actual vs estimated hours and generates reports
"""

from typing import Dict, List, Optional
from datetime import datetime
import json


class ReportGenerator:
    """Generates variance reports comparing actual vs estimated hours"""
    
    def __init__(self):
        """Initialize report generator"""
        self.report_data = []
    
    def compare_hours(
        self,
        actual_hours: Dict[str, float],
        estimated_hours: Dict[str, float]
    ) -> List[Dict]:
        """
        Compare actual vs estimated hours for each project
        
        Args:
            actual_hours: Dictionary of project name -> actual hours
            estimated_hours: Dictionary of project name -> estimated hours
            
        Returns:
            List of project dictionaries with variance data
        """
        report = []
        
        # Get all unique project names
        all_projects = set(actual_hours.keys()) | set(estimated_hours.keys())
        
        for project in all_projects:
            actual = actual_hours.get(project, 0.0)
            estimated = estimated_hours.get(project, 0.0)
            difference = actual - estimated
            
            # Calculate variance percentage
            if estimated > 0:
                variance = (difference / estimated) * 100
            else:
                variance = 100.0 if actual > 0 else 0.0
            
            # Determine status
            if estimated == 0 and actual > 0:
                status = "No Estimate"
            elif actual == 0 and estimated > 0:
                status = "Not Started"
            elif abs(variance) <= 5:
                status = "On Budget"
            elif variance > 5:
                status = "Over Budget"
            else:
                status = "Under Budget"
            
            project_data = {
                'project_name': project,
                'estimated_hours': estimated,
                'actual_hours': actual,
                'difference': difference,
                'variance': variance,
                'status': status
            }
            
            report.append(project_data)
        
        # Sort by variance (highest overages first)
        report.sort(key=lambda x: x['variance'], reverse=True)
        
        self.report_data = report
        return report
    
    def calculate_summary(self, report_data: Optional[List[Dict]] = None) -> Dict[str, float]:
        """
        Calculate summary statistics
        
        Args:
            report_data: Optional report data, uses self.report_data if not provided
            
        Returns:
            Dictionary with summary statistics
        """
        if report_data is None:
            report_data = self.report_data
        
        if not report_data:
            return {
                'total_estimated': 0,
                'total_actual': 0,
                'total_difference': 0,
                'overall_variance': 0,
                'project_count': 0,
                'over_budget_count': 0,
                'under_budget_count': 0,
                'on_budget_count': 0
            }
        
        total_estimated = sum(p['estimated_hours'] for p in report_data)
        total_actual = sum(p['actual_hours'] for p in report_data)
        total_difference = total_actual - total_estimated
        
        overall_variance = (total_difference / total_estimated * 100) if total_estimated > 0 else 0
        
        status_counts = {
            'over_budget': sum(1 for p in report_data if p['status'] == 'Over Budget'),
            'under_budget': sum(1 for p in report_data if p['status'] == 'Under Budget'),
            'on_budget': sum(1 for p in report_data if p['status'] == 'On Budget')
        }
        
        return {
            'total_estimated': total_estimated,
            'total_actual': total_actual,
            'total_difference': total_difference,
            'overall_variance': overall_variance,
            'project_count': len(report_data),
            'over_budget_count': status_counts['over_budget'],
            'under_budget_count': status_counts['under_budget'],
            'on_budget_count': status_counts['on_budget']
        }
    
    def generate_text_report(
        self,
        month: datetime,
        report_data: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate a formatted text report
        
        Args:
            month: Report month
            report_data: Optional report data
            
        Returns:
            Formatted text report
        """
        if report_data is None:
            report_data = self.report_data
        
        summary = self.calculate_summary(report_data)
        month_str = month.strftime("%B %Y")
        
        lines = []
        lines.append("=" * 80)
        lines.append(f"ORGANOGENESIS MONTHLY REPORT - {month_str}")
        lines.append("=" * 80)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        lines.append("SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Total Projects: {summary['project_count']}")
        lines.append(f"Total Estimated Hours: {summary['total_estimated']:.2f}h")
        lines.append(f"Total Actual Hours: {summary['total_actual']:.2f}h")
        lines.append(f"Total Difference: {summary['total_difference']:+.2f}h")
        lines.append(f"Overall Variance: {summary['overall_variance']:+.1f}%")
        lines.append("")
        lines.append(f"Over Budget: {summary['over_budget_count']} projects")
        lines.append(f"On Budget: {summary['on_budget_count']} projects")
        lines.append(f"Under Budget: {summary['under_budget_count']} projects")
        lines.append("")
        
        lines.append("PROJECT DETAILS")
        lines.append("-" * 80)
        lines.append(f"{'Project':<40} {'Est.':<10} {'Actual':<10} {'Diff.':<10} {'Var.':<10} {'Status':<15}")
        lines.append("-" * 80)
        
        for project in report_data:
            name = project['project_name'][:38]
            est = f"{project['estimated_hours']:.1f}h"
            act = f"{project['actual_hours']:.1f}h"
            diff = f"{project['difference']:+.1f}h"
            var = f"{project['variance']:+.1f}%"
            status = project['status']
            
            lines.append(f"{name:<40} {est:<10} {act:<10} {diff:<10} {var:<10} {status:<15}")
        
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def generate_json_report(
        self,
        month: datetime,
        report_data: Optional[List[Dict]] = None
    ) -> str:
        """
        Generate a JSON report
        
        Args:
            month: Report month
            report_data: Optional report data
            
        Returns:
            JSON formatted report
        """
        if report_data is None:
            report_data = self.report_data
        
        summary = self.calculate_summary(report_data)
        
        report = {
            'report_month': month.strftime("%Y-%m"),
            'generated_at': datetime.now().isoformat(),
            'summary': summary,
            'projects': report_data
        }
        
        return json.dumps(report, indent=2)
    
    def save_report(
        self,
        output_path: str,
        month: datetime,
        format: str = 'text',
        report_data: Optional[List[Dict]] = None
    ):
        """
        Save report to file
        
        Args:
            output_path: Path to save report
            month: Report month
            format: Report format ('text' or 'json')
            report_data: Optional report data
        """
        if format == 'json':
            content = self.generate_json_report(month, report_data)
        else:
            content = self.generate_text_report(month, report_data)
        
        with open(output_path, 'w') as f:
            f.write(content)
        
        print(f"Report saved to: {output_path}")
    
    def get_invoice_summary(
        self,
        hourly_rate: Optional[float] = None,
        report_data: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Generate invoice-ready summary
        
        Args:
            hourly_rate: Optional hourly rate for cost calculation
            report_data: Optional report data
            
        Returns:
            Dictionary with invoice information
        """
        if report_data is None:
            report_data = self.report_data
        
        summary = self.calculate_summary(report_data)
        
        invoice_data = {
            'total_hours': summary['total_actual'],
            'projects': []
        }
        
        if hourly_rate:
            invoice_data['hourly_rate'] = hourly_rate
            invoice_data['total_amount'] = summary['total_actual'] * hourly_rate
        
        for project in report_data:
            project_invoice = {
                'name': project['project_name'],
                'hours': project['actual_hours']
            }
            
            if hourly_rate:
                project_invoice['amount'] = project['actual_hours'] * hourly_rate
            
            invoice_data['projects'].append(project_invoice)
        
        return invoice_data


def main():
    """Example usage"""
    # Example data
    actual_hours = {
        "Project A": 45.5,
        "Project B": 30.0,
        "Project C": 52.25
    }
    
    estimated_hours = {
        "Project A": 40.0,
        "Project B": 35.0,
        "Project C": 50.0
    }
    
    # Generate report
    generator = ReportGenerator()
    report_data = generator.compare_hours(actual_hours, estimated_hours)
    
    # Print text report
    month = datetime(2025, 9, 1)
    print(generator.generate_text_report(month))
    
    # Print invoice summary
    print("\n\nINVOICE SUMMARY")
    print("-" * 80)
    invoice = generator.get_invoice_summary(hourly_rate=100)
    print(json.dumps(invoice, indent=2))


if __name__ == "__main__":
    main()
