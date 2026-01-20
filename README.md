# Automated Sensor Data Analysis System

**ESSPI - AI-First, Lightweight, Scalable EDA Solution**

---

## Overview

This system provides fully automated sensor data analysis with zero manual intervention. It processes CSV files from cloud storage, performs comprehensive quality checks and anomaly detection, and generates reports in multiple formats.

**Key Features:**
- ✅ Fully automated pipeline (detection → analysis → delivery)
- ✅ Multiple output formats (Markdown, CSV tables, visualizations, JSON)
- ✅ Structured data formatting (separated date/time columns)
- ✅ Quality scoring and anomaly detection
- ✅ Free tier automation platform integration

---

## Getting Started

### Step 1: Get the Project on Your Computer

**For Non-Technical Users:**

1. **Get the Project Folder:**
   - Ask your technical team to share the ESSPI project folder
   - Or download it from your shared drive/Google Drive
   - Save the entire folder to your Desktop or Documents folder
   - Make sure you can see a folder named "ESSPI" with files inside

2. **Open Terminal/Command Prompt:**
   - **Mac:** Press Cmd + Space, type "Terminal", press Enter
   - **Windows:** Press Windows key, type "Command Prompt" or "PowerShell", press Enter
   
   **Navigate to the folder:**
   - Type `cd ` (c-d-space)
   - **Mac:** Drag the ESSPI folder from Finder into the Terminal window
   - **Windows:** Type the full path like `cd C:\Users\YourName\Desktop\ESSPI`
   - Press Enter

3. **Install Python (if not installed):**
   - Go to https://www.python.org/downloads/
   - Click "Download Python" (latest version)
   - Run the installer
   - **Important:** Check the box that says "Add Python to PATH"
   - Click "Install Now"
   - Close the installer when done

### Step 2: Install Required Tools

Copy and paste this command in your terminal:

```bash
pip install -r requirements.txt
```

Press Enter and wait for it to finish (usually 1-2 minutes). You'll see packages being downloaded and installed.

**If you get an error:** Try `pip3` instead of `pip`:
```bash
pip3 install -r requirements.txt
```

### Step 3: Put Your Data Files in the Right Place

Make sure your CSV sensor files are in the `data/` folder:

- Look for a folder called `data` inside the ESSPI folder
- Copy your CSV files into this `data/` folder
- The system will automatically find them there

### Step 4: Run Analysis

**One Simple Command - Copy and Paste:**

```bash
python automation_workflow.py
```

**Or if that doesn't work, try:**
```bash
python3 automation_workflow.py
```

That's it! The system will:
- ✅ Find your sensor data files automatically in the `data/` folder
- ✅ Format the data (separate date/time columns)
- ✅ Analyze everything
- ✅ Create all reports and charts
- ✅ Show you a summary when done

### Step 5: View Results

Open the `output/` folder to see:
- **ANALYSIS_REPORT.md** - Read this first! (Easy-to-read report)
- **01_time_series.png, 02_statistics.png, etc.** - Charts and graphs
- **00_Complete_Summary.csv, 01_Data_Quality_Summary.csv, etc.** - Data tables for Excel

---

## Where to Put Your Data Files

Place your CSV sensor files in the `data/` folder:

```
ESSPI/
└── data/
    ├── DNOC V3 0002-accelX.csv
    ├── DNOC V3 0002-accelY.csv
    ├── DNOC V3 0002-gas.csv
    ├── DNOC V3 0002-pressure.csv
    └── DNOC V3 0002-temperature.csv
```

The system will automatically detect and analyze all CSV files in this folder.

---

## System Architecture

See **ARCHITECTURE.md** for complete system design and workflow documentation.

**Quick Overview:**
1. Files detected in cloud storage (Google Drive/Data Lake)
2. Automatic download and formatting
3. Quality checks and anomaly detection
4. Report generation (multiple formats)
5. Results uploaded back to storage

---

## Project Structure

```
ESSPI/
├── data/                    # PUT YOUR CSV FILES HERE
│   ├── *.csv                # Sensor data files
│   └── ...
│
├── output/                  # Generated files (created automatically)
│   ├── formatted/           # Formatted CSV files
│   ├── *.png                # Visualizations
│   ├── ANALYSIS_REPORT.md   # Human-readable report
│   ├── analysis_report.json # JSON report
│   └── *.csv                # Summary CSV tables
│
├── ARCHITECTURE.md          # System design documentation
├── README.md                # This file - how to use
│
├── automation_workflow.py   # Main script (run this!)
├── eda_template.py          # Analysis engine
├── data_formatter.py        # Data formatting
├── report_converter.py      # Report conversion
│
├── config.json              # Settings (optional to edit)
├── requirements.txt         # Dependencies
├── automation_setup.sh      # Setup helper
└── run_analysis.sh          # Alternative run script
```

---

## Advanced Usage (Optional)

If you need more control, you can also use:

```bash
# Specify a different data folder
python automation_workflow.py /path/to/your/data

# With site and box identifiers
python automation_workflow.py --site-id "SiteName" --box-id "BoxID"
```

### Using Python Code Directly

```python
from eda_template import run_eda

analyzer = run_eda(
    data_dir="./data",
    site_id="DNOC",
    box_id="V3_0002",
    output_dir="output"
)
```

---

## Output Files

### Visualizations (PNG)

- **01_time_series.png** - Time series for all sensors with anomaly highlighting
- **02_statistics.png** - Box plots, means, ranges, standard deviations
- **03_anomalies.png** - Scatter plots identifying anomalous data points
- **04_correlations.png** - Correlation matrix between sensors

### Documentation

- **ANALYSIS_REPORT.md** - Comprehensive human-readable report with:
  - Executive summary
  - Sensor-by-sensor details
  - Quality assessments
  - Anomaly findings
  - Recommendations

### CSV Summary Tables

- **00_Complete_Summary.csv** - Complete overview of all sensors
- **01_Data_Quality_Summary.csv** - Quality scores and metrics
- **02_Sensor_Statistics.csv** - Statistical measures (mean, std, min, max)
- **03_Sampling_Information.csv** - Timing and interval statistics
- **04_Data_Gaps.csv** - Missing data periods
- **05_Anomalies_Summary.csv** - Anomaly counts and percentages

### Machine-Readable

- **analysis_report.json** - Complete analysis results in JSON format
- **workflow_results.json** - Automation workflow execution summary

---

## Configuration

Edit `config.json` to customize:

```json
{
  "sensor_mapping": {
    "your-file.csv": "Sensor_Name"
  },
  "analysis_settings": {
    "anomaly_method": "iqr",
    "anomaly_threshold": 3.0,
    "gap_threshold_seconds": 30
  }
}
```

---

## Automation Setup

### Option 1: n8n (Recommended - Free)

**Prerequisites:**
- n8n account (free): https://n8n.io
- Google Drive account
- Python installed on server/computer

**Setup Steps:**

1. **Prepare Your Server:**
   ```bash
   pip install -r requirements.txt
   python automation_workflow.py /path/to/data --site-id "Test" --box-id "Test1"
   ```

2. **Create Google Drive Folders:**
   ```
   Sensor Data/
   ├── incoming/          (for new CSV files)
   └── results/           (for analysis outputs)
   ```

3. **Configure n8n Workflow:**
   - **Google Drive Trigger:** Watch `Sensor Data/incoming/` for new CSV files
   - **Download File:** Get the CSV file
   - **Execute Command:** Run `python automation_workflow.py {{ file_path }} --output ./output/`
   - **Upload Results:** Upload all files from output/ to `Sensor Data/results/`
   - **Email Notification:** Send completion alert (optional)

4. **Activate Workflow:** Enable the workflow in n8n dashboard

**Result:** Fully automated - files are analyzed and results uploaded automatically!

### Option 2: Cron Job (Self-Hosted)

```bash
# Add to crontab (runs hourly)
0 * * * * cd /path/to/esspi && python automation_workflow.py ./temp/ --output ./output/$(date +%Y-%m-%d-%H-%M-%S)
```

### Option 3: Make.com / Zapier

Similar setup to n8n:
- Set trigger: Google Drive file upload
- Add action: Execute script/webhook
- Upload results back to Drive

---

## Data Format

### Input Format (What Your Files Should Look Like)

Your CSV files should have this structure:

```csv
time,value
2026-01-18T00:00:04.306242262Z,70.1719970703125
2026-01-18T00:00:14.244681128Z,70.1719970703125
```

Just two columns: `time` and `value`. Place these files in the `data/` folder.

### Output Format (What You Get)

After formatting, your data will have separated columns:

```csv
time,date,time_only,year,month,day_of_month,day_of_week,hour,minute,second,value
2026-01-18T00:00:04Z,2026-01-18,00:00:04,2026,1,18,Monday,0,0,4,70.17
```

This makes it easier to analyze in Excel or other tools.

---

## Troubleshooting

### Issue: No CSV files found
**Solution:** Verify files are in the specified directory with `.csv` extension

### Issue: Analysis fails
**Solution:** 
- Check Python version (3.8+ required)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check file permissions

### Issue: Reports not converting
**Solution:** Ensure analysis completed successfully and JSON report exists

### Issue: Memory errors with large files
**Solution:** Process sensors individually or use data chunking

---

## Performance

**Typical Runtime:**
- 5 sensors, 40K records: 5-10 seconds
- Quality checks: <1 second
- Anomaly detection: <1 second
- Visualization: 2-5 seconds
- Report generation: 1-2 seconds

**Total:** ~10-20 seconds per analysis

---

## Customization

### Adding New Sensors

Simply add CSV files to data directory. System automatically detects and analyzes them.

### Custom Quality Checks

Extend `SensorDataAnalyzer` class in `eda_template.py` to add custom checks.

### Additional Visualizations

Add new plotting methods to `SensorDataAnalyzer` class.

---

## Support

- **Architecture:** See ARCHITECTURE.md for complete system design
- **Examples:** Check output/ folder for sample results

---

## License

This project is provided as-is for ESSPI use.

---

**For complete architecture details and automation setup, see ARCHITECTURE.md**
