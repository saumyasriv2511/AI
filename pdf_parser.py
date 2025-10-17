"""
PDF Parser Module
Extracts estimated hours from PDF documents
"""

import PyPDF2
import re
from typing import Dict, List, Optional
import pandas as pd
from pathlib import Path


class PDFEstimateParser:
    """Parser for extracting project estimates from PDF files"""
    
    def __init__(self, pdf_path: str):
        """
        Initialize PDF parser
        
        Args:
            pdf_path: Path to the PDF file
        """
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    def extract_text(self) -> str:
        """
        Extract all text from PDF
        
        Returns:
            Extracted text as a single string
        """
        text = ""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
        
        return text
    
    def parse_table_format(self, text: str) -> Dict[str, float]:
        """
        Parse estimates from table-formatted text
        Looks for patterns like:
        - Project Name | Hours | ...
        - Project Name: 40 hours
        - Project Name - 40h
        
        Args:
            text: Extracted PDF text
            
        Returns:
            Dictionary mapping project names to estimated hours
        """
        estimates = {}
        
        # Split into lines
        lines = text.split('\n')
        
        # Pattern 1: "Project Name: 40 hours" or "Project Name: 40h"
        pattern1 = re.compile(r'([A-Za-z0-9\s\-_&]+?):\s*(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|h)', re.IGNORECASE)
        
        # Pattern 2: "Project Name | 40 | ..." (table format)
        pattern2 = re.compile(r'([A-Za-z0-9\s\-_&]+?)\s*[\|]\s*(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|h)?', re.IGNORECASE)
        
        # Pattern 3: "Project Name - 40 hours"
        pattern3 = re.compile(r'([A-Za-z0-9\s\-_&]+?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|h)', re.IGNORECASE)
        
        # Pattern 4: "40 hours - Project Name" (reversed)
        pattern4 = re.compile(r'(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|h)\s*[-–]\s*([A-Za-z0-9\s\-_&]+)', re.IGNORECASE)
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Try pattern 1
            match = pattern1.search(line)
            if match:
                project_name = match.group(1).strip()
                hours = float(match.group(2))
                estimates[project_name] = hours
                continue
            
            # Try pattern 2
            match = pattern2.search(line)
            if match:
                project_name = match.group(1).strip()
                hours = float(match.group(2))
                # Validate it looks like a project name (not too short)
                if len(project_name) > 2 and not project_name.isdigit():
                    estimates[project_name] = hours
                continue
            
            # Try pattern 3
            match = pattern3.search(line)
            if match:
                project_name = match.group(1).strip()
                hours = float(match.group(2))
                estimates[project_name] = hours
                continue
            
            # Try pattern 4
            match = pattern4.search(line)
            if match:
                hours = float(match.group(1))
                project_name = match.group(2).strip()
                estimates[project_name] = hours
                continue
        
        return estimates
    
    def parse_estimates(self) -> Dict[str, float]:
        """
        Parse estimates from PDF
        
        Returns:
            Dictionary mapping project names to estimated hours
        """
        text = self.extract_text()
        return self.parse_table_format(text)
    
    def parse_with_metadata(self) -> Dict[str, Dict[str, any]]:
        """
        Parse estimates with additional metadata (client, brand, medium, etc.)
        
        Returns:
            Dictionary with project names as keys and metadata as values
        """
        text = self.extract_text()
        estimates = self.parse_table_format(text)
        
        # For now, return basic structure
        # This can be enhanced based on the specific PDF format
        result = {}
        for project, hours in estimates.items():
            result[project] = {
                'estimated_hours': hours,
                'client': '',  # To be filled from PDF or manually
                'brand': '',
                'medium': ''
            }
        
        return result
    
    def validate_estimates(self, estimates: Dict[str, float]) -> bool:
        """
        Validate that parsed estimates make sense
        
        Args:
            estimates: Dictionary of project estimates
            
        Returns:
            True if estimates appear valid
        """
        if not estimates:
            print("Warning: No estimates found in PDF")
            return False
        
        for project, hours in estimates.items():
            if hours <= 0:
                print(f"Warning: Invalid hours for {project}: {hours}")
                return False
            if hours > 1000:  # Sanity check
                print(f"Warning: Unusually high hours for {project}: {hours}")
        
        return True


class CSVEstimateParser:
    """Parser for extracting project estimates from CSV files (alternative format)"""
    
    def __init__(self, csv_path: str):
        """
        Initialize CSV parser
        
        Args:
            csv_path: Path to the CSV file
        """
        self.csv_path = Path(csv_path)
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    def parse_estimates(self) -> Dict[str, float]:
        """
        Parse estimates from CSV
        Expected columns: Project, Hours (or similar variations)
        
        Returns:
            Dictionary mapping project names to estimated hours
        """
        try:
            df = pd.read_csv(self.csv_path)
            
            # Find project name column (case insensitive)
            project_col = None
            hours_col = None
            
            for col in df.columns:
                col_lower = col.lower().strip()
                if 'project' in col_lower or 'name' in col_lower:
                    project_col = col
                if 'hour' in col_lower or 'estimate' in col_lower:
                    hours_col = col
            
            if project_col is None or hours_col is None:
                raise ValueError("Could not find project or hours columns in CSV")
            
            # Create dictionary
            estimates = {}
            for _, row in df.iterrows():
                project = str(row[project_col]).strip()
                hours = float(row[hours_col])
                if project and hours > 0:
                    estimates[project] = hours
            
            return estimates
        
        except Exception as e:
            print(f"Error parsing CSV: {e}")
            return {}


def main():
    """Example usage"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python pdf_parser.py <path_to_pdf_or_csv>")
        return
    
    file_path = sys.argv[1]
    path = Path(file_path)
    
    if path.suffix.lower() == '.pdf':
        parser = PDFEstimateParser(file_path)
        estimates = parser.parse_estimates()
    elif path.suffix.lower() == '.csv':
        parser = CSVEstimateParser(file_path)
        estimates = parser.parse_estimates()
    else:
        print("Unsupported file format. Please provide PDF or CSV file.")
        return
    
    print("Parsed Estimates:")
    print("-" * 50)
    for project, hours in sorted(estimates.items()):
        print(f"{project}: {hours:.2f} hours")


if __name__ == "__main__":
    main()
