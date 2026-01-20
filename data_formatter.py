"""
Data Formatter - Pre-process CSV files to separate date/time columns
This should run BEFORE analysis for better structured data
"""

import pandas as pd
from pathlib import Path
from datetime import datetime


def format_sensor_data(input_dir, output_dir=None):
    """
    Format sensor CSV files by separating date/time columns
    
    Args:
        input_dir: Directory containing raw CSV files
        output_dir: Output directory (creates 'formatted' subdirectory if None)
    """
    input_path = Path(input_dir)
    
    if output_dir is None:
        output_dir = input_path / 'formatted'
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(exist_ok=True, parents=True)
    
    csv_files = list(input_path.glob("*.csv"))
    
    if not csv_files:
        print(f"No CSV files found in {input_path}")
        return
    
    print(f"📊 Formatting {len(csv_files)} sensor files...")
    
    for csv_file in csv_files:
        try:
            # Read original file
            df = pd.read_csv(csv_file)
            
            # Convert time column to datetime
            df['time'] = pd.to_datetime(df['time'])
            
            # Extract separate columns
            df['date'] = df['time'].dt.date
            df['time_only'] = df['time'].dt.time
            df['hour'] = df['time'].dt.hour
            df['minute'] = df['time'].dt.minute
            df['second'] = df['time'].dt.second
            df['day_of_week'] = df['time'].dt.day_name()
            df['day_of_month'] = df['time'].dt.day
            df['month'] = df['time'].dt.month
            df['year'] = df['time'].dt.year
            
            # Reorder columns: date/time info first, then value
            column_order = [
                'time', 'date', 'time_only', 'year', 'month', 
                'day_of_month', 'day_of_week', 'hour', 'minute', 'second', 'value'
            ]
            df = df[column_order]
            
            # Save formatted file
            output_file = output_dir / csv_file.name
            df.to_csv(output_file, index=False)
            
            print(f"  ✓ {csv_file.name}: {len(df)} records formatted")
            
        except Exception as e:
            print(f"  ✗ Error formatting {csv_file.name}: {e}")
    
    print(f"\n✅ Formatted files saved to {output_dir}/")
    return output_dir


if __name__ == "__main__":
    import sys
    
    input_directory = sys.argv[1] if len(sys.argv) > 1 else "."
    output_directory = sys.argv[2] if len(sys.argv) > 2 else None
    
    format_sensor_data(input_directory, output_directory)
