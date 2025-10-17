# Quick Start Guide

Get started with the Organogenesis Monthly Report Generator in 5 minutes!

## Step 1: Install Dependencies (1 minute)

```bash
# Option A: Use setup script (recommended)
./setup.sh

# Option B: Manual installation
pip install -r requirements.txt
cp .env.example .env
```

## Step 2: Configure API Credentials (2 minutes)

Edit `.env` file with your credentials:

```bash
nano .env  # or use your favorite editor
```

### Getting Your Credentials:

**Toggl API Token** (30 seconds):
- Visit: https://track.toggl.com/profile
- Copy your API token

**Notion Integration** (90 seconds):
1. Go to: https://www.notion.so/my-integrations
2. Click "+ New integration"
3. Name it "Organogenesis Reports"
4. Copy the integration token
5. Open your Notion page where you want reports
6. Click "Share" → Invite your integration
7. Copy the page ID from the URL

## Step 3: Prepare Estimates File (1 minute)

### Option A: Use CSV (easiest)

Copy the template:
```bash
cp estimates_template.csv estimates.csv
```

Edit with your projects:
```csv
Project,Hours
Website Redesign,40
Social Media Campaign,25
Video Production,60
```

### Option B: Create PDF

Create a PDF with your estimates in any of these formats:
- `Project Name: 40 hours`
- `Project Name - 40h`
- `Project Name | 40`

## Step 4: Test Connection (30 seconds)

```bash
python test_integrations.py
```

You should see:
```
✅ Toggl: PASS
✅ Notion: PASS
```

## Step 5: Generate Your First Report (30 seconds)

```bash
python generate_monthly_report.py estimates.csv
```

That's it! 🎉

## What Happens Next?

The script will:
1. ✅ Fetch your Toggl time entries for last month
2. ✅ Parse your estimates file
3. ✅ Calculate variances
4. ✅ Create a Notion database (first time only)
5. ✅ Add all projects to the database
6. ✅ Create a monthly report page in Notion
7. ✅ Save local reports to `reports/` folder

## View Your Report

1. Open Notion
2. Go to the parent page you specified
3. Find "Organogenesis Report - [Month Year]"
4. View the database for detailed project tracking

## Next Steps

### Set Up Automation

Add to your crontab to run automatically on the 1st of each month:

```bash
crontab -e
```

Add this line:
```cron
0 9 1 * * cd /path/to/workspace && python3 generate_monthly_report.py /path/to/estimates.csv
```

### Create Monthly Report View in Notion

1. Open your "Organogenesis Projects" database
2. Click "+ New view" → Table
3. Name it "Monthly Summary"
4. Filter by month
5. Show sum totals at bottom

## Common Issues

### "No time entries found"
→ Make sure your Toggl entries have the "Organogenesis" tag

### "Notion API error"
→ Did you share the page with your integration?

### "No estimates found"
→ Use CSV format or check PDF has selectable text

## Need Help?

- Read the full README.md
- Check the Troubleshooting section
- Run `python generate_monthly_report.py --help`

---

**Pro Tip:** Save your estimates file as `estimates.csv` in the workspace directory, and you can just run `python generate_monthly_report.py estimates.csv` each month!
