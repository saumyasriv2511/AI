"""
Toggl API Integration Module
Fetches time entries for Organogenesis tagged projects
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import base64
import os


class TogglClient:
    """Client for interacting with Toggl Track API v9"""
    
    BASE_URL = "https://api.track.toggl.com/api/v9"
    
    def __init__(self, api_token: str):
        """
        Initialize Toggl client
        
        Args:
            api_token: Toggl API token
        """
        self.api_token = api_token
        self.headers = self._create_headers()
    
    def _create_headers(self) -> Dict[str, str]:
        """Create authentication headers for Toggl API"""
        auth_string = f"{self.api_token}:api_token"
        encoded = base64.b64encode(auth_string.encode()).decode()
        return {
            "Authorization": f"Basic {encoded}",
            "Content-Type": "application/json"
        }
    
    def get_workspace_id(self) -> Optional[int]:
        """
        Get the first workspace ID for the authenticated user
        
        Returns:
            Workspace ID or None if not found
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/workspaces",
                headers=self.headers
            )
            response.raise_for_status()
            workspaces = response.json()
            if workspaces:
                return workspaces[0]['id']
            return None
        except Exception as e:
            print(f"Error fetching workspace: {e}")
            return None
    
    def get_time_entries(
        self, 
        start_date: datetime, 
        end_date: datetime,
        workspace_id: Optional[int] = None
    ) -> List[Dict]:
        """
        Fetch time entries for a date range
        
        Args:
            start_date: Start date for time entries
            end_date: End date for time entries
            workspace_id: Optional workspace ID
            
        Returns:
            List of time entry dictionaries
        """
        if workspace_id is None:
            workspace_id = self.get_workspace_id()
            if workspace_id is None:
                raise ValueError("No workspace found")
        
        # Format dates as ISO 8601
        start = start_date.strftime("%Y-%m-%dT00:00:00Z")
        end = end_date.strftime("%Y-%m-%dT23:59:59Z")
        
        try:
            response = requests.get(
                f"{self.BASE_URL}/me/time_entries",
                headers=self.headers,
                params={
                    "start_date": start,
                    "end_date": end
                }
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching time entries: {e}")
            return []
    
    def get_tags(self, workspace_id: int) -> List[Dict]:
        """
        Get all tags for a workspace
        
        Args:
            workspace_id: Workspace ID
            
        Returns:
            List of tag dictionaries
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/workspaces/{workspace_id}/tags",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching tags: {e}")
            return []
    
    def get_projects(self, workspace_id: int) -> List[Dict]:
        """
        Get all projects for a workspace
        
        Args:
            workspace_id: Workspace ID
            
        Returns:
            List of project dictionaries
        """
        try:
            response = requests.get(
                f"{self.BASE_URL}/workspaces/{workspace_id}/projects",
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching projects: {e}")
            return []
    
    def filter_organogenesis_entries(self, time_entries: List[Dict]) -> List[Dict]:
        """
        Filter time entries to only those tagged with 'Organogenesis'
        
        Args:
            time_entries: List of time entry dictionaries
            
        Returns:
            Filtered list containing only Organogenesis tagged entries
        """
        organogenesis_entries = []
        
        for entry in time_entries:
            tags = entry.get('tags', [])
            # Check if 'Organogenesis' tag exists (case-insensitive)
            if any('organogenesis' in tag.lower() for tag in tags):
                organogenesis_entries.append(entry)
        
        return organogenesis_entries
    
    def aggregate_hours_by_project(
        self, 
        time_entries: List[Dict],
        projects: List[Dict]
    ) -> Dict[str, float]:
        """
        Aggregate total hours by project
        
        Args:
            time_entries: List of time entry dictionaries
            projects: List of project dictionaries for name mapping
            
        Returns:
            Dictionary mapping project names to total hours
        """
        # Create project ID to name mapping
        project_map = {p['id']: p['name'] for p in projects}
        
        # Aggregate hours
        project_hours = {}
        
        for entry in time_entries:
            duration = entry.get('duration', 0)  # Duration in seconds
            project_id = entry.get('project_id')
            
            if duration <= 0:  # Skip running entries
                continue
            
            project_name = project_map.get(project_id, 'No Project')
            hours = duration / 3600  # Convert seconds to hours
            
            if project_name in project_hours:
                project_hours[project_name] += hours
            else:
                project_hours[project_name] = hours
        
        return project_hours
    
    def get_previous_month_range(self) -> tuple[datetime, datetime]:
        """
        Get the start and end dates for the previous month
        
        Returns:
            Tuple of (start_date, end_date) for previous month
        """
        today = datetime.now()
        # First day of current month
        first_of_month = today.replace(day=1)
        # Last day of previous month
        last_of_previous = first_of_month - timedelta(days=1)
        # First day of previous month
        first_of_previous = last_of_previous.replace(day=1)
        
        return first_of_previous, last_of_previous
    
    def get_organogenesis_monthly_report(self, year: int, month: int) -> Dict[str, float]:
        """
        Get aggregated hours for Organogenesis projects for a specific month
        
        Args:
            year: Year (e.g., 2025)
            month: Month (1-12)
            
        Returns:
            Dictionary mapping project names to total hours
        """
        # Calculate date range
        start_date = datetime(year, month, 1)
        
        # Calculate last day of month
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(days=1)
        
        # Get workspace
        workspace_id = self.get_workspace_id()
        if not workspace_id:
            raise ValueError("No workspace found")
        
        # Fetch data
        time_entries = self.get_time_entries(start_date, end_date, workspace_id)
        projects = self.get_projects(workspace_id)
        
        # Filter to Organogenesis entries
        org_entries = self.filter_organogenesis_entries(time_entries)
        
        # Aggregate by project
        return self.aggregate_hours_by_project(org_entries, projects)


def main():
    """Example usage of TogglClient"""
    api_token = os.getenv('TOGGL_API_TOKEN')
    if not api_token:
        print("Error: TOGGL_API_TOKEN environment variable not set")
        return
    
    client = TogglClient(api_token)
    
    # Get previous month's data
    start_date, end_date = client.get_previous_month_range()
    print(f"Fetching Organogenesis time entries from {start_date.date()} to {end_date.date()}")
    
    # Get report
    report = client.get_organogenesis_monthly_report(
        start_date.year,
        start_date.month
    )
    
    print("\nOrganogenesis Project Hours:")
    print("-" * 50)
    for project, hours in sorted(report.items()):
        print(f"{project}: {hours:.2f} hours")


if __name__ == "__main__":
    main()
