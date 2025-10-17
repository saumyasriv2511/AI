# Organogenesis Monthly Report Generator

Automated system for generating monthly time tracking reports comparing actual hours (from Toggl) vs estimated hours (from PDF/CSV) for Organogenesis projects.

## Features

✅ **Toggl Integration** - Automatically fetches time entries tagged with "Organogenesis"  
✅ **PDF/CSV Parsing** - Extracts estimated hours from uploaded estimate documents  
✅ **Variance Analysis** - Compares actual vs estimated hours with detailed calculations  
✅ **Notion Integration** - Creates database and monthly report pages automatically  
✅ **Local Reports** - Generates both text and JSON reports for local archiving  
✅ **Invoice-Ready Data** - Provides all necessary information for manual invoice creation  

## Architecture

```
┌─────────────────┐
│  Toggl Track    │ ──► Actual hours (tagged "Organogenesis")
└─────────────────┘
                           │
                           ▼
┌─────────────────┐    ┌──────────────────┐
│  PDF/CSV File   │ ──►│  Report Engine   │
└─────────────────┘    └──────────────────┘
 Estimated hours           │
                           ▼
                    ┌──────────────────┐
                    │  Notion Database │
                    │  + Report Pages  │
                    └──────────────────┘
```

## Installation

### 1. Clone or Download

```bash
cd /path/to/workspace
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Credentials

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:

```env
TOGGL_API_TOKEN=your_toggl_api_token_here
NOTION_API_TOKEN=your_notion_integration_token_here
NOTION_PARENT_PAGE_ID=your_notion_page_id_here
```

#### Getting API Credentials:

**Toggl API Token:**
1. Go to https://track.toggl.com/profile
2. Scroll to "API Token" section
3. Copy your API token

**Notion Integration Token:**
1. Go to https://www.notion.so/my-integrations
2. Click "+ New integration"
3. Name it "Organogenesis Reports" and select your workspace
4. Copy the "Internal Integration Token"

**Notion Parent Page ID:**
1. Open the Notion page where you want reports created
2. Copy the page ID from the URL:
   ```
   https://www.notion.so/Your-Page-Title-1234567890abcdef?...
                                         ^^^^^^^^^^^^^^^^
                                         This is your page ID
   ```
3. **Important:** Share the page with your integration:
   - Click "Share" on the page
   - Invite your integration by name

## Usage

### Basic Usage

Generate a report for the previous month:

```bash
python generate_monthly_report.py path/to/estimates.pdf
```

Or with a CSV file:

```bash
python generate_monthly_report.py path/to/estimates.csv
```

### Advanced Usage

Specify a custom month:

```bash
python generate_monthly_report.py estimates.pdf --year 2025 --month 9
```

Skip Notion upload (local reports only):

```bash
python generate_monthly_report.py estimates.pdf --no-notion
```

Use an existing Notion database:

```bash
python generate_monthly_report.py estimates.pdf --notion-database-id abc123xyz
```

### Command-Line Options

```
usage: generate_monthly_report.py [-h] [--year YEAR] [--month MONTH]
                                  [--no-local] [--no-notion]
                                  [--notion-database-id NOTION_DATABASE_ID]
                                  estimates_file

positional arguments:
  estimates_file        Path to estimates file (PDF or CSV)

optional arguments:
  -h, --help            Show help message
  --year YEAR           Year for report (defaults to previous month)
  --month MONTH         Month for report (1-12, defaults to previous month)
  --no-local            Skip saving local report files
  --no-notion           Skip saving to Notion
  --notion-database-id  Existing Notion database ID (optional)
```

## Estimates File Format

### PDF Format

The PDF parser looks for patterns like:

```
Project Name: 40 hours
Another Project - 35h
Third Project | 50 | hours
```

### CSV Format

Create a CSV with columns:

```csv
Project,Hours
Website Redesign,40
Social Media Campaign,25
Video Production,60
```

**Template:** See `estimates_template.csv` for an example.

## Notion Database Schema

The system creates a database with these fields:

| Field | Type | Description |
|-------|------|-------------|
| Project Name | Title | Name of the project |
| Client | Rich Text | Client name |
| Brand | Rich Text | Brand name |
| Estimate (Hours) | Number | Estimated hours |
| Actual Hours | Number | Actual tracked hours |
| Difference | Formula | Actual - Estimated |
| Variance % | Formula | (Difference / Estimated) × 100 |
| Month | Date | Report month |
| Medium | Select | Project medium (Digital, Print, Video, etc.) |
| Status | Select | Budget status (Under/On/Over Budget) |

### Monthly Report View

Create a view in Notion to see monthly summaries:

1. Open your Organogenesis Projects database
2. Click "+ New view" → Table
3. Name it "Monthly Report"
4. Add these filters:
   - Month is within → This month (or any date range)
5. Add calculations at bottom:
   - Estimate (Hours) → Sum
   - Actual Hours → Sum
   - Difference → Sum

## Automation

### Monthly Automation (First Day of Month)

**Option 1: Cron Job (Linux/Mac)**

Add to your crontab (`crontab -e`):

```cron
# Run on the 1st of each month at 9 AM
0 9 1 * * cd /path/to/workspace && /path/to/python generate_monthly_report.py /path/to/estimates.pdf
```

**Option 2: Task Scheduler (Windows)**

1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Monthly, 1st day at 9:00 AM
4. Action: Start a program
5. Program: `python`
6. Arguments: `generate_monthly_report.py C:\path\to\estimates.pdf`
7. Start in: `C:\path\to\workspace`

**Option 3: GitHub Actions**

Create `.github/workflows/monthly-report.yml`:

```yaml
name: Monthly Organogenesis Report

on:
  schedule:
    - cron: '0 9 1 * *'  # 9 AM on 1st of each month
  workflow_dispatch:  # Allow manual trigger

jobs:
  generate-report:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Generate report
        env:
          TOGGL_API_TOKEN: ${{ secrets.TOGGL_API_TOKEN }}
          NOTION_API_TOKEN: ${{ secrets.NOTION_API_TOKEN }}
          NOTION_PARENT_PAGE_ID: ${{ secrets.NOTION_PARENT_PAGE_ID }}
        run: python generate_monthly_report.py estimates.pdf
```

## Module Usage

You can also use the modules programmatically:

### Toggl Integration

```python
from toggl_integration import TogglClient
from datetime import datetime

client = TogglClient('your_api_token')

# Get previous month's Organogenesis hours
report = client.get_organogenesis_monthly_report(2025, 9)
print(report)  # {'Project A': 45.5, 'Project B': 30.0}
```

### PDF Parsing

```python
from pdf_parser import PDFEstimateParser

parser = PDFEstimateParser('estimates.pdf')
estimates = parser.parse_estimates()
print(estimates)  # {'Project A': 40.0, 'Project B': 35.0}
```

### Notion Integration

```python
from notion_integration import NotionClient
from datetime import datetime

client = NotionClient('your_integration_token')

# Create database
db_id = client.create_database('parent_page_id')

# Add project entry
client.add_project_entry(
    database_id=db_id,
    project_name='Website Redesign',
    estimated_hours=40.0,
    actual_hours=45.5,
    month=datetime(2025, 9, 1),
    client='Acme Corp',
    medium='Digital'
)
```

### Report Generation

```python
from report_generator import ReportGenerator
from datetime import datetime

generator = ReportGenerator()

actual = {'Project A': 45.5, 'Project B': 30.0}
estimated = {'Project A': 40.0, 'Project B': 35.0}

report = generator.compare_hours(actual, estimated)
summary = generator.calculate_summary()

# Generate text report
print(generator.generate_text_report(datetime(2025, 9, 1)))

# Get invoice data
invoice = generator.get_invoice_summary(hourly_rate=100)
```

## Output

### Local Reports

Reports are saved to the `reports/` directory:

- `organogenesis_report_2025-09.txt` - Human-readable text report
- `organogenesis_report_2025-09.json` - Machine-readable JSON report

### Notion Output

1. **Database:** "Organogenesis Projects" with all project entries
2. **Report Page:** "Organogenesis Report - September 2025" with:
   - Summary statistics
   - Project-by-project breakdown
   - Variance analysis
   - Status indicators

## Troubleshooting

### "No time entries found"

- Verify your time entries in Toggl have the "Organogenesis" tag
- Check the date range is correct
- Ensure time entries are not running (must be stopped)

### "No estimates found in PDF"

- Check PDF is not scanned/image-based (must have selectable text)
- Verify the format matches expected patterns
- Try using CSV format instead
- Use `python pdf_parser.py your_file.pdf` to test parsing

### "Notion API error"

- Verify your integration token is correct
- Ensure the parent page is shared with your integration
- Check the page ID is correct (no extra characters)

### "Module not found"

```bash
pip install -r requirements.txt
```

### "Environment variable not set"

Make sure you've created a `.env` file with all required credentials, or set them in your environment:

```bash
export TOGGL_API_TOKEN=your_token
export NOTION_API_TOKEN=your_token
export NOTION_PARENT_PAGE_ID=your_page_id
```

## Project Structure

```
.
├── generate_monthly_report.py    # Main orchestrator script
├── toggl_integration.py          # Toggl API client
├── pdf_parser.py                 # PDF/CSV estimate parser
├── notion_integration.py         # Notion API client
├── report_generator.py           # Report comparison logic
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template
├── .env                          # Your credentials (not in git)
├── README.md                     # This file
└── reports/                      # Generated reports (created automatically)
```

## Contributing

Feel free to enhance this system:

- Add support for more PDF formats
- Implement email notifications
- Add data visualization
- Support for multiple clients/tags
- Integration with other time tracking tools

## License

This project is provided as-is for Organogenesis project management.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the module documentation
3. Test individual modules with example scripts

---

**Last Updated:** 2025-10-17
**Version:** 1.0.0
