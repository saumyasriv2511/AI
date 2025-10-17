"""
Notion API Integration Module
Creates and manages Organogenesis project database and reports
"""

import requests
from typing import Dict, List, Optional
from datetime import datetime
import os


class NotionClient:
    """Client for interacting with Notion API"""
    
    BASE_URL = "https://api.notion.com/v1"
    API_VERSION = "2022-06-28"
    
    def __init__(self, api_token: str):
        """
        Initialize Notion client
        
        Args:
            api_token: Notion integration token
        """
        self.api_token = api_token
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json",
            "Notion-Version": self.API_VERSION
        }
    
    def create_database(
        self, 
        parent_page_id: str, 
        title: str = "Organogenesis Projects"
    ) -> Optional[str]:
        """
        Create a new database for Organogenesis projects
        
        Args:
            parent_page_id: ID of the parent page
            title: Title for the database
            
        Returns:
            Database ID or None if creation failed
        """
        database_schema = {
            "parent": {"type": "page_id", "page_id": parent_page_id},
            "title": [
                {
                    "type": "text",
                    "text": {"content": title}
                }
            ],
            "properties": {
                "Project Name": {
                    "title": {}
                },
                "Client": {
                    "rich_text": {}
                },
                "Brand": {
                    "rich_text": {}
                },
                "Estimate (Hours)": {
                    "number": {
                        "format": "number"
                    }
                },
                "Actual Hours": {
                    "number": {
                        "format": "number"
                    }
                },
                "Difference": {
                    "formula": {
                        "expression": "prop(\"Actual Hours\") - prop(\"Estimate (Hours)\")"
                    }
                },
                "Variance %": {
                    "formula": {
                        "expression": "if(prop(\"Estimate (Hours)\") > 0, round((prop(\"Difference\") / prop(\"Estimate (Hours)\")) * 100), 0)"
                    }
                },
                "Month": {
                    "date": {}
                },
                "Medium": {
                    "select": {
                        "options": [
                            {"name": "Digital", "color": "blue"},
                            {"name": "Print", "color": "green"},
                            {"name": "Video", "color": "red"},
                            {"name": "Social Media", "color": "purple"},
                            {"name": "Web", "color": "orange"},
                            {"name": "Other", "color": "gray"}
                        ]
                    }
                },
                "Status": {
                    "select": {
                        "options": [
                            {"name": "Under Budget", "color": "green"},
                            {"name": "On Budget", "color": "blue"},
                            {"name": "Over Budget", "color": "red"}
                        ]
                    }
                }
            }
        }
        
        try:
            response = requests.post(
                f"{self.BASE_URL}/databases",
                headers=self.headers,
                json=database_schema
            )
            response.raise_for_status()
            result = response.json()
            return result.get('id')
        except Exception as e:
            print(f"Error creating database: {e}")
            if hasattr(e, 'response'):
                print(f"Response: {e.response.text}")
            return None
    
    def add_project_entry(
        self,
        database_id: str,
        project_name: str,
        estimated_hours: float,
        actual_hours: float,
        month: datetime,
        client: str = "",
        brand: str = "",
        medium: str = ""
    ) -> Optional[str]:
        """
        Add a project entry to the database
        
        Args:
            database_id: Database ID
            project_name: Name of the project
            estimated_hours: Estimated hours
            actual_hours: Actual hours tracked
            month: Month of the report
            client: Client name
            brand: Brand name
            medium: Medium type
            
        Returns:
            Page ID or None if creation failed
        """
        # Determine status based on variance
        difference = actual_hours - estimated_hours
        if estimated_hours > 0:
            variance = (difference / estimated_hours) * 100
        else:
            variance = 0
        
        if abs(variance) <= 5:
            status = "On Budget"
        elif variance > 5:
            status = "Over Budget"
        else:
            status = "Under Budget"
        
        page_data = {
            "parent": {"database_id": database_id},
            "properties": {
                "Project Name": {
                    "title": [
                        {
                            "text": {"content": project_name}
                        }
                    ]
                },
                "Estimate (Hours)": {
                    "number": estimated_hours
                },
                "Actual Hours": {
                    "number": actual_hours
                },
                "Month": {
                    "date": {
                        "start": month.strftime("%Y-%m-%d")
                    }
                }
            }
        }
        
        # Add optional fields if provided
        if client:
            page_data["properties"]["Client"] = {
                "rich_text": [{"text": {"content": client}}]
            }
        
        if brand:
            page_data["properties"]["Brand"] = {
                "rich_text": [{"text": {"content": brand}}]
            }
        
        if medium:
            page_data["properties"]["Medium"] = {
                "select": {"name": medium}
            }
        
        if status:
            page_data["properties"]["Status"] = {
                "select": {"name": status}
            }
        
        try:
            response = requests.post(
                f"{self.BASE_URL}/pages",
                headers=self.headers,
                json=page_data
            )
            response.raise_for_status()
            result = response.json()
            return result.get('id')
        except Exception as e:
            print(f"Error adding project entry: {e}")
            if hasattr(e, 'response'):
                print(f"Response: {e.response.text}")
            return None
    
    def create_monthly_report_page(
        self,
        parent_page_id: str,
        month: datetime,
        report_data: List[Dict],
        summary: Dict[str, float]
    ) -> Optional[str]:
        """
        Create a monthly report page
        
        Args:
            parent_page_id: ID of the parent page
            month: Report month
            report_data: List of project dictionaries
            summary: Summary statistics
            
        Returns:
            Page ID or None if creation failed
        """
        month_str = month.strftime("%B %Y")
        
        # Build page content
        children = [
            {
                "object": "block",
                "type": "heading_1",
                "heading_1": {
                    "rich_text": [{"type": "text", "text": {"content": f"Organogenesis Monthly Report - {month_str}"}}]
                }
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {"type": "text", "text": {"content": f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}"}}
                    ]
                }
            },
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "Summary"}}]
                }
            }
        ]
        
        # Add summary
        summary_text = f"""
Total Estimated Hours: {summary.get('total_estimated', 0):.2f}
Total Actual Hours: {summary.get('total_actual', 0):.2f}
Total Difference: {summary.get('total_difference', 0):.2f}
Overall Variance: {summary.get('overall_variance', 0):.1f}%
Number of Projects: {summary.get('project_count', 0)}
        """.strip()
        
        children.append({
            "object": "block",
            "type": "code",
            "code": {
                "rich_text": [{"type": "text", "text": {"content": summary_text}}],
                "language": "plain text"
            }
        })
        
        # Add project details heading
        children.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "Project Details"}}]
            }
        })
        
        # Add project table
        for project in report_data:
            project_name = project.get('project_name', 'Unknown')
            estimated = project.get('estimated_hours', 0)
            actual = project.get('actual_hours', 0)
            difference = project.get('difference', 0)
            variance = project.get('variance', 0)
            
            status_emoji = "✅" if abs(variance) <= 5 else "⚠️" if variance > 5 else "💚"
            
            project_text = f"{status_emoji} **{project_name}**\n"
            project_text += f"   • Estimated: {estimated:.2f}h | Actual: {actual:.2f}h | "
            project_text += f"Difference: {difference:+.2f}h ({variance:+.1f}%)"
            
            children.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"type": "text", "text": {"content": project_text}}]
                }
            })
        
        # Create page
        page_data = {
            "parent": {"page_id": parent_page_id},
            "properties": {
                "title": {
                    "title": [
                        {
                            "text": {"content": f"Organogenesis Report - {month_str}"}
                        }
                    ]
                }
            },
            "children": children
        }
        
        try:
            response = requests.post(
                f"{self.BASE_URL}/pages",
                headers=self.headers,
                json=page_data
            )
            response.raise_for_status()
            result = response.json()
            return result.get('id')
        except Exception as e:
            print(f"Error creating report page: {e}")
            if hasattr(e, 'response'):
                print(f"Response: {e.response.text}")
            return None
    
    def search_database(self, title: str) -> Optional[str]:
        """
        Search for a database by title
        
        Args:
            title: Database title to search for
            
        Returns:
            Database ID or None if not found
        """
        try:
            response = requests.post(
                f"{self.BASE_URL}/search",
                headers=self.headers,
                json={
                    "filter": {
                        "property": "object",
                        "value": "database"
                    },
                    "query": title
                }
            )
            response.raise_for_status()
            results = response.json().get('results', [])
            
            for result in results:
                db_title = result.get('title', [])
                if db_title and db_title[0].get('text', {}).get('content') == title:
                    return result.get('id')
            
            return None
        except Exception as e:
            print(f"Error searching for database: {e}")
            return None
    
    def query_database(
        self,
        database_id: str,
        filter_dict: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Query database for entries
        
        Args:
            database_id: Database ID
            filter_dict: Optional filter criteria
            
        Returns:
            List of database entries
        """
        query = {}
        if filter_dict:
            query['filter'] = filter_dict
        
        try:
            response = requests.post(
                f"{self.BASE_URL}/databases/{database_id}/query",
                headers=self.headers,
                json=query
            )
            response.raise_for_status()
            return response.json().get('results', [])
        except Exception as e:
            print(f"Error querying database: {e}")
            return []


def main():
    """Example usage"""
    api_token = os.getenv('NOTION_API_TOKEN')
    parent_page_id = os.getenv('NOTION_PARENT_PAGE_ID')
    
    if not api_token or not parent_page_id:
        print("Error: NOTION_API_TOKEN and NOTION_PARENT_PAGE_ID environment variables must be set")
        return
    
    client = NotionClient(api_token)
    
    # Example: Create database
    print("Creating Organogenesis Projects database...")
    db_id = client.create_database(parent_page_id)
    
    if db_id:
        print(f"Database created successfully: {db_id}")
        
        # Example: Add a project entry
        print("\nAdding example project entry...")
        page_id = client.add_project_entry(
            database_id=db_id,
            project_name="Sample Project",
            estimated_hours=40.0,
            actual_hours=45.5,
            month=datetime(2025, 9, 1),
            client="Sample Client",
            brand="Sample Brand",
            medium="Digital"
        )
        
        if page_id:
            print(f"Project entry created: {page_id}")
    else:
        print("Failed to create database")


if __name__ == "__main__":
    main()
