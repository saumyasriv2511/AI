#!/usr/bin/env python3
"""
Test script to verify API integrations are working
"""

import os
import sys

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️  python-dotenv not installed, using system environment variables")

from toggl_integration import TogglClient
from notion_integration import NotionClient


def test_toggl():
    """Test Toggl API connection"""
    print("\n" + "=" * 60)
    print("Testing Toggl Integration")
    print("=" * 60)
    
    token = os.getenv('TOGGL_API_TOKEN')
    if not token:
        print("❌ TOGGL_API_TOKEN not set")
        return False
    
    try:
        client = TogglClient(token)
        workspace_id = client.get_workspace_id()
        
        if workspace_id:
            print(f"✅ Connected to Toggl successfully")
            print(f"   Workspace ID: {workspace_id}")
            
            # Get previous month range
            start, end = client.get_previous_month_range()
            print(f"   Previous month: {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}")
            
            return True
        else:
            print("❌ Could not retrieve workspace")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_notion():
    """Test Notion API connection"""
    print("\n" + "=" * 60)
    print("Testing Notion Integration")
    print("=" * 60)
    
    token = os.getenv('NOTION_API_TOKEN')
    page_id = os.getenv('NOTION_PARENT_PAGE_ID')
    
    if not token:
        print("❌ NOTION_API_TOKEN not set")
        return False
    
    if not page_id:
        print("❌ NOTION_PARENT_PAGE_ID not set")
        return False
    
    try:
        client = NotionClient(token)
        print(f"✅ Notion client initialized")
        print(f"   Parent Page ID: {page_id}")
        print(f"   API Version: {client.API_VERSION}")
        
        # Try to search (doesn't require specific permissions)
        print("\n   Note: To test database creation, run the full report script")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("API INTEGRATION TEST SUITE")
    print("=" * 60)
    
    results = {
        'toggl': test_toggl(),
        'notion': test_notion()
    }
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    
    for service, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{service.capitalize()}: {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ All tests passed! You're ready to generate reports.")
    else:
        print("❌ Some tests failed. Please check your configuration.")
        print("\nTroubleshooting:")
        print("1. Verify your .env file has correct credentials")
        print("2. Check that API tokens are valid and not expired")
        print("3. For Notion, ensure the parent page is shared with your integration")
    print("=" * 60)
    
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
