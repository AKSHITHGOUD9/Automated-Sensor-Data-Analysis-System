"""
Complete Automation Workflow
Runs the full pipeline: Format → Analyze → Convert Reports
Designed to be called by automation platforms (n8n, Make, etc.)
"""

import sys
from pathlib import Path
from data_formatter import format_sensor_data
from eda_template import run_eda
from report_converter import ReportConverter
import json


def run_complete_workflow(data_dir, site_id=None, box_id=None, output_base_dir='output'):
    """
    Complete automated workflow:
    1. Format sensor data (separate date/time)
    2. Run EDA analysis
    3. Convert reports to multiple formats
    
    Args:
        data_dir: Directory with raw CSV files
        site_id: Site identifier
        box_id: Box identifier
        output_base_dir: Base output directory
    
    Returns:
        dict: Results summary
    """
    print("🚀 Starting Complete Automation Workflow...")
    print("=" * 60)
    
    results = {
        'status': 'running',
        'steps': {},
        'output_paths': {}
    }
    
    # Step 1: Format data
    print("\n📝 Step 1: Formatting Sensor Data...")
    try:
        formatted_dir = format_sensor_data(data_dir, output_base_dir + '/formatted')
        results['steps']['formatting'] = 'success'
        results['output_paths']['formatted_data'] = str(formatted_dir)
        print("  ✓ Data formatted successfully")
    except Exception as e:
        results['steps']['formatting'] = f'error: {str(e)}'
        print(f"  ✗ Formatting failed: {e}")
        results['status'] = 'error'
        return results
    
    # Step 2: Run EDA
    print("\n🔍 Step 2: Running EDA Analysis...")
    try:
        sensor_mapping = {
            'DNOC V3 0002-accelX.csv': 'Acceleration_X',
            'DNOC V3 0002-accelY.csv': 'Acceleration_Y',
            'DNOC V3 0002-gas.csv': 'Gas_Sensor',
            'DNOC V3 0002-pressure.csv': 'Pressure',
            'DNOC V3 0002-temperature.csv': 'Temperature'
        }
        
        analyzer = run_eda(
            data_dir=str(formatted_dir),
            site_id=site_id or "Unknown",
            box_id=box_id or "Unknown",
            sensor_mapping=sensor_mapping,
            output_dir=output_base_dir
        )
        
        results['steps']['analysis'] = 'success'
        results['output_paths']['analysis'] = output_base_dir
        print("  ✓ Analysis completed successfully")
    except Exception as e:
        results['steps']['analysis'] = f'error: {str(e)}'
        print(f"  ✗ Analysis failed: {e}")
        results['status'] = 'error'
        return results
    
    # Step 3: Convert reports
    print("\n📄 Step 3: Converting Reports...")
    try:
        json_report = Path(output_base_dir) / 'analysis_report.json'
        if json_report.exists():
            converter = ReportConverter(json_report, output_base_dir)
            converter.convert_all()
            results['steps']['report_conversion'] = 'success'
            results['output_paths']['reports'] = str(output_base_dir)
            print("  ✓ Reports converted successfully")
        else:
            results['steps']['report_conversion'] = 'skipped: no report found'
            print("  ⚠ Report JSON not found, skipping conversion")
    except Exception as e:
        results['steps']['report_conversion'] = f'error: {str(e)}'
        print(f"  ✗ Report conversion failed: {e}")
    
    # Create workflow summary
    results['status'] = 'completed'
    results['summary'] = {
        'formatted_files': len(list(Path(formatted_dir).glob('*.csv'))) if formatted_dir else 0,
        'output_directory': output_base_dir,
        'all_steps_completed': all(
            'error' not in str(v) for v in results['steps'].values()
        )
    }
    
    # Save workflow results
    results_file = Path(output_base_dir) / 'workflow_results.json'
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n" + "=" * 60)
    print("✅ Workflow Complete!")
    print(f"📁 All outputs saved to: {output_base_dir}/")
    print(f"📊 Results summary: {results_file}")
    
    return results


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    
    parser = argparse.ArgumentParser(description='Complete Automation Workflow')
    parser.add_argument('data_dir', nargs='?', default=None, help='Directory with CSV files (default: data/)')
    parser.add_argument('--site-id', help='Site identifier')
    parser.add_argument('--box-id', help='Box identifier')
    parser.add_argument('--output', default='output', help='Output directory')
    
    args = parser.parse_args()
    
    # Use data/ folder by default if it exists, otherwise current directory
    if args.data_dir is None:
        if Path("data").exists() and list(Path("data").glob("*.csv")):
            data_dir = "data"
        else:
            data_dir = "."
    else:
        data_dir = args.data_dir
    
    results = run_complete_workflow(
        data_dir=data_dir,
        site_id=args.site_id,
        box_id=args.box_id,
        output_base_dir=args.output
    )
    
    # Exit with appropriate code for automation platforms
    sys.exit(0 if results['status'] == 'completed' else 1)
