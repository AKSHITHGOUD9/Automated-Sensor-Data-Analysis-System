"""
AI-First EDA Template for Sensor Data Analysis
ESSPI - Lightweight, Scalable, Reusable
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
import json
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)


class SensorDataAnalyzer:
    """
    Lightweight, AI-friendly sensor data analyzer
    Designed for fast iteration and scalability
    """
    
    def __init__(self, data_dir, site_id=None, box_id=None):
        """
        Initialize analyzer
        
        Args:
            data_dir: Directory containing CSV files
            site_id: Site identifier (optional)
            box_id: Box identifier (optional)
        """
        self.data_dir = Path(data_dir)
        self.site_id = site_id or "Unknown"
        self.box_id = box_id or "Unknown"
        self.data = {}
        self.quality_report = {}
        self.anomalies = {}
        
    def load_data(self, sensor_mapping=None, use_formatted=True):
        """
        Load all sensor CSV files
        
        Args:
            sensor_mapping: Dict mapping filenames to sensor names
                          e.g., {'accelX.csv': 'Acceleration_X'}
            use_formatted: If True, prefer formatted files (with separated date/time)
        """
        # Check for formatted directory first if use_formatted is True
        if use_formatted:
            formatted_dir = self.data_dir / 'formatted'
            if formatted_dir.exists() and list(formatted_dir.glob("*.csv")):
                csv_files = list(formatted_dir.glob("*.csv"))
                print(f"📊 Loading {len(csv_files)} formatted sensor files...")
            else:
                csv_files = list(self.data_dir.glob("*.csv"))
                print(f"📊 Loading {len(csv_files)} sensor files...")
        else:
            csv_files = list(self.data_dir.glob("*.csv"))
            print(f"📊 Loading {len(csv_files)} sensor files...")
        
        if not csv_files:
            raise ValueError(f"No CSV files found in {self.data_dir}")
        
        for csv_file in csv_files:
            sensor_name = sensor_mapping.get(csv_file.name, csv_file.stem) if sensor_mapping else csv_file.stem
            
            try:
                df = pd.read_csv(csv_file)
                
                # Handle both formatted (with date/time columns) and raw (time column)
                if 'time' in df.columns:
                    df['time'] = pd.to_datetime(df['time'])
                elif 'date' in df.columns and 'time_only' in df.columns:
                    # Reconstruct time from separated date/time
                    df['time'] = pd.to_datetime(df['date'].astype(str) + ' ' + df['time_only'].astype(str))
                
                df = df.sort_values('time').reset_index(drop=True)
                df['sensor'] = sensor_name
                
                self.data[sensor_name] = df
                print(f"  ✓ {sensor_name}: {len(df)} records")
                
            except Exception as e:
                print(f"  ✗ Error loading {csv_file.name}: {e}")
        
        return self
    
    def data_quality_check(self):
        """
        Fast data quality assessment
        Returns quality metrics for each sensor
        """
        print("\n🔍 Running Data Quality Checks...")
        
        for sensor_name, df in self.data.items():
            report = {
                'sensor': sensor_name,
                'total_records': len(df),
                'missing_values': df['value'].isna().sum(),
                'duplicate_timestamps': df['time'].duplicated().sum(),
                'time_span': {
                    'start': df['time'].min().isoformat(),
                    'end': df['time'].max().isoformat(),
                    'duration_hours': (df['time'].max() - df['time'].min()).total_seconds() / 3600
                },
                'sampling_stats': {
                    'mean_interval_seconds': df['time'].diff().mean().total_seconds(),
                    'median_interval_seconds': df['time'].diff().median().total_seconds(),
                    'std_interval_seconds': df['time'].diff().std().total_seconds()
                },
                'value_stats': {
                    'mean': float(df['value'].mean()),
                    'std': float(df['value'].std()),
                    'min': float(df['value'].min()),
                    'max': float(df['value'].max()),
                    'median': float(df['value'].median())
                },
                'data_gaps': self._detect_gaps(df),
                'quality_score': 100  # Will be adjusted based on issues
            }
            
            # Adjust quality score based on issues
            if report['missing_values'] > 0:
                report['quality_score'] -= 10
            if report['duplicate_timestamps'] > 0:
                report['quality_score'] -= 10
            if len(report['data_gaps']) > 0:
                report['quality_score'] -= len(report['data_gaps']) * 5
            
            self.quality_report[sensor_name] = report
            
            # Print summary
            status = "✓" if report['quality_score'] >= 90 else "⚠" if report['quality_score'] >= 70 else "✗"
            print(f"  {status} {sensor_name}: {report['quality_score']}/100 "
                  f"(Missing: {report['missing_values']}, Gaps: {len(report['data_gaps'])})")
        
        return self.quality_report
    
    def _detect_gaps(self, df, threshold_seconds=30):
        """Detect gaps in time series data"""
        gaps = []
        time_diffs = df['time'].diff()
        
        for idx, diff in enumerate(time_diffs):
            if pd.notna(diff) and diff.total_seconds() > threshold_seconds:
                gaps.append({
                    'start': df.iloc[idx-1]['time'].isoformat(),
                    'end': df.iloc[idx]['time'].isoformat(),
                    'duration_seconds': diff.total_seconds()
                })
        
        return gaps
    
    def detect_anomalies(self, method='iqr', threshold=3.0):
        """
        Detect anomalies using statistical methods
        
        Args:
            method: 'iqr' (Interquartile Range) or 'zscore'
            threshold: Threshold for anomaly detection
        """
        print(f"\n🚨 Detecting Anomalies (method: {method})...")
        
        for sensor_name, df in self.data.items():
            values = df['value'].values
            
            if method == 'iqr':
                Q1 = np.percentile(values, 25)
                Q3 = np.percentile(values, 75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                anomalies = df[(df['value'] < lower_bound) | (df['value'] > upper_bound)]
            
            elif method == 'zscore':
                mean = np.mean(values)
                std = np.std(values)
                z_scores = np.abs((values - mean) / std)
                anomalies = df[z_scores > threshold]
            
            self.anomalies[sensor_name] = {
                'count': len(anomalies),
                'percentage': len(anomalies) / len(df) * 100,
                'anomalies': anomalies[['time', 'value']].to_dict('records') if len(anomalies) > 0 else []
            }
            
            if len(anomalies) > 0:
                print(f"  ⚠ {sensor_name}: {len(anomalies)} anomalies ({self.anomalies[sensor_name]['percentage']:.2f}%)")
            else:
                print(f"  ✓ {sensor_name}: No anomalies detected")
        
        return self.anomalies
    
    def visualize_sensors(self, output_dir='output'):
        """
        Generate comprehensive visualizations
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        print(f"\n📈 Generating Visualizations...")
        
        # 1. Time series for all sensors
        self._plot_time_series(output_path)
        
        # 2. Statistical summaries
        self._plot_statistics(output_path)
        
        # 3. Anomaly visualization
        self._plot_anomalies(output_path)
        
        # 4. Correlation matrix (if multiple sensors)
        if len(self.data) > 1:
            self._plot_correlations(output_path)
        
        print(f"  ✓ Visualizations saved to {output_path}/")
        
        return output_path
    
    def _plot_time_series(self, output_path):
        """Plot time series for all sensors"""
        n_sensors = len(self.data)
        fig, axes = plt.subplots(n_sensors, 1, figsize=(16, 4*n_sensors))
        
        if n_sensors == 1:
            axes = [axes]
        
        for idx, (sensor_name, df) in enumerate(self.data.items()):
            ax = axes[idx]
            
            # Plot main time series
            ax.plot(df['time'], df['value'], linewidth=1, alpha=0.7, label='Values')
            
            # Highlight anomalies if detected
            if sensor_name in self.anomalies and len(self.anomalies[sensor_name]['anomalies']) > 0:
                anomaly_df = pd.DataFrame(self.anomalies[sensor_name]['anomalies'])
                anomaly_df['time'] = pd.to_datetime(anomaly_df['time'])
                ax.scatter(anomaly_df['time'], anomaly_df['value'], 
                          color='red', s=50, alpha=0.6, label='Anomalies', zorder=5)
            
            # Add statistics
            mean_val = df['value'].mean()
            std_val = df['value'].std()
            ax.axhline(mean_val, color='green', linestyle='--', alpha=0.5, label=f'Mean: {mean_val:.3f}')
            ax.fill_between(df['time'], mean_val - std_val, mean_val + std_val, 
                          alpha=0.2, color='green', label=f'±1 Std')
            
            ax.set_title(f'{sensor_name} - Time Series', fontsize=12, fontweight='bold')
            ax.set_xlabel('Time')
            ax.set_ylabel('Value')
            ax.legend(loc='best')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path / '01_time_series.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_statistics(self, output_path):
        """Plot statistical summaries"""
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        sensors = list(self.data.keys())
        stats_data = []
        
        for sensor_name in sensors:
            df = self.data[sensor_name]
            stats_data.append({
                'Sensor': sensor_name,
                'Mean': df['value'].mean(),
                'Std': df['value'].std(),
                'Min': df['value'].min(),
                'Max': df['value'].max()
            })
        
        stats_df = pd.DataFrame(stats_data)
        
        # Box plots
        axes[0, 0].boxplot([self.data[s]['value'].values for s in sensors], 
                          labels=sensors, vert=True)
        axes[0, 0].set_title('Value Distribution (Box Plot)', fontweight='bold')
        axes[0, 0].set_ylabel('Value')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Bar chart of means
        axes[0, 1].bar(sensors, stats_df['Mean'], alpha=0.7, color='steelblue')
        axes[0, 1].set_title('Mean Values by Sensor', fontweight='bold')
        axes[0, 1].set_ylabel('Mean Value')
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Range comparison
        x_pos = np.arange(len(sensors))
        axes[1, 0].bar(x_pos, stats_df['Max'] - stats_df['Min'], alpha=0.7, color='coral')
        axes[1, 0].set_xticks(x_pos)
        axes[1, 0].set_xticklabels(sensors, rotation=45)
        axes[1, 0].set_title('Value Range (Max - Min)', fontweight='bold')
        axes[1, 0].set_ylabel('Range')
        
        # Standard deviation
        axes[1, 1].bar(sensors, stats_df['Std'], alpha=0.7, color='mediumseagreen')
        axes[1, 1].set_title('Standard Deviation by Sensor', fontweight='bold')
        axes[1, 1].set_ylabel('Standard Deviation')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(output_path / '02_statistics.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_anomalies(self, output_path):
        """Plot anomalies for each sensor"""
        n_sensors = len(self.data)
        if n_sensors == 0:
            return
        
        fig, axes = plt.subplots(n_sensors, 1, figsize=(16, 4*n_sensors))
        if n_sensors == 1:
            axes = [axes]
        
        for idx, (sensor_name, df) in enumerate(self.data.items()):
            ax = axes[idx]
            
            # Plot normal data
            normal_mask = np.ones(len(df), dtype=bool)
            if sensor_name in self.anomalies and len(self.anomalies[sensor_name]['anomalies']) > 0:
                anomaly_times = pd.to_datetime([a['time'] for a in self.anomalies[sensor_name]['anomalies']])
                normal_mask = ~df['time'].isin(anomaly_times)
            
            ax.scatter(df[normal_mask]['time'], df[normal_mask]['value'], 
                      alpha=0.5, s=10, color='blue', label='Normal')
            
            # Plot anomalies
            if sensor_name in self.anomalies and len(self.anomalies[sensor_name]['anomalies']) > 0:
                anomaly_df = pd.DataFrame(self.anomalies[sensor_name]['anomalies'])
                anomaly_df['time'] = pd.to_datetime(anomaly_df['time'])
                ax.scatter(anomaly_df['time'], anomaly_df['value'], 
                          color='red', s=100, alpha=0.8, label='Anomalies', zorder=5, marker='x')
            
            ax.set_title(f'{sensor_name} - Anomaly Detection', fontsize=12, fontweight='bold')
            ax.set_xlabel('Time')
            ax.set_ylabel('Value')
            ax.legend()
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_path / '03_anomalies.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    def _plot_correlations(self, output_path):
        """Plot correlation matrix between sensors"""
        if len(self.data) < 2:
            return
        
        # Resample all sensors to common time index for correlation
        all_times = set()
        for df in self.data.values():
            all_times.update(df['time'])
        
        common_times = sorted(all_times)
        correlation_data = {}
        
        for sensor_name, df in self.data.items():
            df_indexed = df.set_index('time')
            df_resampled = df_indexed.reindex(common_times, method='nearest')
            correlation_data[sensor_name] = df_resampled['value'].values
        
        corr_df = pd.DataFrame(correlation_data)
        corr_matrix = corr_df.corr()
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Sensor Correlation Matrix', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path / '04_correlations.png', dpi=150, bbox_inches='tight')
        plt.close()
    
    def generate_report(self, output_dir='output'):
        """
        Generate comprehensive JSON report
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Convert all data to JSON-serializable format
        quality_report_serializable = {}
        for sensor, report in self.quality_report.items():
            quality_report_serializable[sensor] = {
                'sensor': str(report['sensor']),
                'total_records': int(report['total_records']),
                'missing_values': int(report['missing_values']),
                'duplicate_timestamps': int(report['duplicate_timestamps']),
                'time_span': {
                    'start': str(report['time_span']['start']),
                    'end': str(report['time_span']['end']),
                    'duration_hours': float(report['time_span']['duration_hours'])
                },
                'sampling_stats': {
                    'mean_interval_seconds': float(report['sampling_stats']['mean_interval_seconds']),
                    'median_interval_seconds': float(report['sampling_stats']['median_interval_seconds']),
                    'std_interval_seconds': float(report['sampling_stats']['std_interval_seconds']) if pd.notna(report['sampling_stats']['std_interval_seconds']) else None
                },
                'value_stats': {
                    'mean': float(report['value_stats']['mean']),
                    'std': float(report['value_stats']['std']),
                    'min': float(report['value_stats']['min']),
                    'max': float(report['value_stats']['max']),
                    'median': float(report['value_stats']['median'])
                },
                'data_gaps': [
                    {
                        'start': str(gap['start']),
                        'end': str(gap['end']),
                        'duration_seconds': float(gap['duration_seconds'])
                    }
                    for gap in report['data_gaps']
                ],
                'quality_score': float(report['quality_score'])
            }
        
        report = {
            'metadata': {
                'site_id': str(self.site_id),
                'box_id': str(self.box_id),
                'analysis_date': datetime.now().isoformat(),
                'total_sensors': int(len(self.data))
            },
            'data_quality': quality_report_serializable,
            'anomalies': {
                sensor: {
                    'count': int(info['count']),
                    'percentage': float(info['percentage'])
                }
                for sensor, info in self.anomalies.items()
            },
            'summary': {
                'total_sensors': int(self._generate_summary()['total_sensors']),
                'total_records': int(self._generate_summary()['total_records']),
                'data_quality_avg': float(self._generate_summary()['data_quality_avg']),
                'total_anomalies': int(self._generate_summary()['total_anomalies']),
                'sensors_with_anomalies': int(self._generate_summary()['sensors_with_anomalies'])
            }
        }
        
        report_path = output_path / 'analysis_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Report saved to {report_path}")
        
        # Also create a human-readable summary
        self._print_summary()
        
        return report
    
    def _generate_summary(self):
        """Generate text summary"""
        summary = {
            'total_sensors': len(self.data),
            'total_records': sum(len(df) for df in self.data.values()),
            'data_quality_avg': np.mean([r['quality_score'] for r in self.quality_report.values()]),
            'total_anomalies': sum(info['count'] for info in self.anomalies.values()),
            'sensors_with_anomalies': sum(1 for info in self.anomalies.values() if info['count'] > 0)
        }
        return summary
    
    def _print_summary(self):
        """Print human-readable summary"""
        print("\n" + "="*60)
        print("📊 ANALYSIS SUMMARY")
        print("="*60)
        print(f"Site ID: {self.site_id}")
        print(f"Box ID: {self.box_id}")
        print(f"Total Sensors: {len(self.data)}")
        print(f"Total Records: {sum(len(df) for df in self.data.values()):,}")
        
        avg_quality = np.mean([r['quality_score'] for r in self.quality_report.values()])
        print(f"Average Data Quality Score: {avg_quality:.1f}/100")
        
        total_anomalies = sum(info['count'] for info in self.anomalies.values())
        print(f"Total Anomalies Detected: {total_anomalies}")
        
        print("\nSensor Details:")
        for sensor_name, df in self.data.items():
            quality = self.quality_report[sensor_name]['quality_score']
            anomalies = self.anomalies[sensor_name]['count']
            print(f"  • {sensor_name}: {len(df):,} records, "
                  f"Quality: {quality}/100, Anomalies: {anomalies}")
        
        print("="*60)


def run_eda(data_dir, site_id=None, box_id=None, sensor_mapping=None, output_dir='output'):
    """
    Main function to run complete EDA pipeline
    
    Args:
        data_dir: Directory containing CSV files
        site_id: Site identifier
        box_id: Box identifier  
        sensor_mapping: Optional mapping of filenames to sensor names
        output_dir: Output directory for results
    """
    analyzer = SensorDataAnalyzer(data_dir, site_id, box_id)
    
    # Load data
    analyzer.load_data(sensor_mapping)
    
    # Quality checks
    analyzer.data_quality_check()
    
    # Anomaly detection
    analyzer.detect_anomalies(method='iqr', threshold=3.0)
    
    # Visualizations
    analyzer.visualize_sensors(output_dir)
    
    # Generate report
    analyzer.generate_report(output_dir)
    
    return analyzer


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) > 1:
        data_directory = sys.argv[1]
    else:
        # Default to data/ folder if it exists, otherwise current directory
        if Path("data").exists() and list(Path("data").glob("*.csv")):
            data_directory = "data"
        else:
            data_directory = "."
    
    # Sensor name mapping (optional - for cleaner names)
    sensor_mapping = {
        'DNOC V3 0002-accelX.csv': 'Acceleration_X',
        'DNOC V3 0002-accelY.csv': 'Acceleration_Y',
        'DNOC V3 0002-gas.csv': 'Gas_Sensor',
        'DNOC V3 0002-pressure.csv': 'Pressure',
        'DNOC V3 0002-temperature.csv': 'Temperature'
    }
    
    # Extract site/box info from directory or files if available
    site_id = "DNOC"
    box_id = "V3_0002"
    
    print("🚀 Starting AI-First EDA Analysis...")
    print(f"📁 Data Directory: {data_directory}\n")
    
    analyzer = run_eda(
        data_dir=data_directory,
        site_id=site_id,
        box_id=box_id,
        sensor_mapping=sensor_mapping,
        output_dir='output'
    )
    
    print("\n✅ Analysis Complete!")
