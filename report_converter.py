"""
Report Converter - Convert JSON reports to human-readable formats
Generates: Markdown docs, CSV tables, and structured data files
"""

import json
import pandas as pd
from pathlib import Path
from datetime import datetime


class ReportConverter:
    """Convert JSON analysis reports to multiple human-readable formats"""
    
    def __init__(self, json_report_path, output_dir='output'):
        """
        Initialize converter
        
        Args:
            json_report_path: Path to analysis_report.json
            output_dir: Output directory for converted files
        """
        self.json_path = Path(json_report_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        with open(self.json_path, 'r') as f:
            self.report = json.load(f)
    
    def convert_all(self):
        """Convert to all formats"""
        print("📄 Converting report to multiple formats...")
        
        # 1. Markdown documentation
        self.create_markdown_report()
        
        # 2. CSV tables
        self.create_csv_tables()
        
        # 3. Structured summary CSV
        self.create_summary_csv()
        
        print(f"✓ All reports saved to {self.output_dir}/")
    
    def create_markdown_report(self):
        """Create human-readable Markdown report"""
        md_path = self.output_dir / 'ANALYSIS_REPORT.md'
        
        md_content = []
        
        # Header
        md_content.append("# 📊 Sensor Data Analysis Report\n")
        md_content.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        md_content.append("---\n\n")
        
        # Metadata
        metadata = self.report['metadata']
        md_content.append("## 📋 Overview\n\n")
        md_content.append(f"- **Site ID:** {metadata['site_id']}\n")
        md_content.append(f"- **Box ID:** {metadata['box_id']}\n")
        md_content.append(f"- **Analysis Date:** {metadata['analysis_date']}\n")
        md_content.append(f"- **Total Sensors:** {metadata['total_sensors']}\n\n")
        
        # Summary
        summary = self.report['summary']
        md_content.append("## 📈 Summary\n\n")
        md_content.append(f"- **Total Records:** {summary['total_records']:,}\n")
        md_content.append(f"- **Average Data Quality:** {summary['data_quality_avg']:.1f}/100\n")
        md_content.append(f"- **Total Anomalies:** {summary['total_anomalies']}\n")
        md_content.append(f"- **Sensors with Anomalies:** {summary['sensors_with_anomalies']}\n\n")
        
        # Data Quality Section
        md_content.append("## ✅ Data Quality Assessment\n\n")
        md_content.append("| Sensor | Records | Quality Score | Missing Values | Data Gaps |\n")
        md_content.append("|--------|---------|---------------|----------------|----------|\n")
        
        for sensor_name, quality in self.report['data_quality'].items():
            md_content.append(
                f"| {sensor_name} | {quality['total_records']:,} | "
                f"{quality['quality_score']:.0f}/100 | {quality['missing_values']} | "
                f"{len(quality['data_gaps'])} |\n"
            )
        
        md_content.append("\n")
        
        # Sensor Details
        md_content.append("## 🔍 Sensor Details\n\n")
        
        for sensor_name, quality in self.report['data_quality'].items():
            md_content.append(f"### {sensor_name}\n\n")
            
            # Statistics
            stats = quality['value_stats']
            md_content.append("**Value Statistics:**\n")
            md_content.append(f"- Mean: {stats['mean']:.4f}\n")
            md_content.append(f"- Std Deviation: {stats['std']:.4f}\n")
            md_content.append(f"- Min: {stats['min']:.4f}\n")
            md_content.append(f"- Max: {stats['max']:.4f}\n")
            md_content.append(f"- Median: {stats['median']:.4f}\n\n")
            
            # Time Span
            time_span = quality['time_span']
            md_content.append("**Time Coverage:**\n")
            md_content.append(f"- Start: {time_span['start']}\n")
            md_content.append(f"- End: {time_span['end']}\n")
            md_content.append(f"- Duration: {time_span['duration_hours']:.2f} hours\n\n")
            
            # Sampling
            sampling = quality['sampling_stats']
            md_content.append("**Sampling Statistics:**\n")
            md_content.append(f"- Mean Interval: {sampling['mean_interval_seconds']:.2f} seconds\n")
            md_content.append(f"- Median Interval: {sampling['median_interval_seconds']:.2f} seconds\n\n")
            
            # Data Gaps
            if quality['data_gaps']:
                md_content.append("**⚠️ Data Gaps Detected:**\n")
                for i, gap in enumerate(quality['data_gaps'], 1):
                    duration_min = gap['duration_seconds'] / 60
                    md_content.append(
                        f"{i}. Gap from {gap['start']} to {gap['end']} "
                        f"({duration_min:.1f} minutes)\n"
                    )
                md_content.append("\n")
            else:
                md_content.append("**✓ No data gaps detected**\n\n")
            
            # Anomalies
            anomaly_info = self.report['anomalies'].get(sensor_name, {})
            if anomaly_info['count'] > 0:
                md_content.append(
                    f"**🚨 Anomalies:** {anomaly_info['count']} detected "
                    f"({anomaly_info['percentage']:.2f}% of data)\n\n"
                )
            else:
                md_content.append("**✓ No anomalies detected**\n\n")
            
            md_content.append("---\n\n")
        
        # Recommendations
        md_content.append("## 💡 Recommendations\n\n")
        
        # Check for issues
        issues = []
        for sensor_name, quality in self.report['data_quality'].items():
            if quality['quality_score'] < 90:
                issues.append(f"- {sensor_name} has quality score {quality['quality_score']:.0f}/100")
            if len(quality['data_gaps']) > 0:
                issues.append(f"- {sensor_name} has {len(quality['data_gaps'])} data gaps")
        
        anomaly_sensors = [
            name for name, info in self.report['anomalies'].items() 
            if info['count'] > 0
        ]
        if anomaly_sensors:
            issues.append(f"- Review anomalies in: {', '.join(anomaly_sensors)}")
        
        if issues:
            md_content.append("**Actions Required:**\n\n")
            for issue in issues:
                md_content.append(f"{issue}\n")
            md_content.append("\n")
        else:
            md_content.append("**✓ All sensors showing good data quality**\n\n")
        
        # Write file
        with open(md_path, 'w') as f:
            f.write(''.join(md_content))
        
        print(f"  ✓ Markdown report: {md_path}")
    
    def create_csv_tables(self):
        """Create separate CSV tables for different aspects"""
        
        # 1. Data Quality Summary
        quality_data = []
        for sensor_name, quality in self.report['data_quality'].items():
            quality_data.append({
                'Sensor': sensor_name,
                'Total Records': quality['total_records'],
                'Quality Score': quality['quality_score'],
                'Missing Values': quality['missing_values'],
                'Duplicate Timestamps': quality['duplicate_timestamps'],
                'Data Gaps Count': len(quality['data_gaps']),
                'Start Time': quality['time_span']['start'],
                'End Time': quality['time_span']['end'],
                'Duration Hours': quality['time_span']['duration_hours']
            })
        
        df_quality = pd.DataFrame(quality_data)
        df_quality.to_csv(self.output_dir / '01_Data_Quality_Summary.csv', index=False)
        print(f"  ✓ Data Quality CSV: 01_Data_Quality_Summary.csv")
        
        # 2. Sensor Statistics
        stats_data = []
        for sensor_name, quality in self.report['data_quality'].items():
            stats = quality['value_stats']
            stats_data.append({
                'Sensor': sensor_name,
                'Mean': stats['mean'],
                'Std Deviation': stats['std'],
                'Min': stats['min'],
                'Max': stats['max'],
                'Median': stats['median']
            })
        
        df_stats = pd.DataFrame(stats_data)
        df_stats.to_csv(self.output_dir / '02_Sensor_Statistics.csv', index=False)
        print(f"  ✓ Statistics CSV: 02_Sensor_Statistics.csv")
        
        # 3. Sampling Information
        sampling_data = []
        for sensor_name, quality in self.report['data_quality'].items():
            sampling = quality['sampling_stats']
            sampling_data.append({
                'Sensor': sensor_name,
                'Mean Interval (seconds)': sampling['mean_interval_seconds'],
                'Median Interval (seconds)': sampling['median_interval_seconds'],
                'Std Interval (seconds)': sampling['std_interval_seconds'] or 0
            })
        
        df_sampling = pd.DataFrame(sampling_data)
        df_sampling.to_csv(self.output_dir / '03_Sampling_Information.csv', index=False)
        print(f"  ✓ Sampling CSV: 03_Sampling_Information.csv")
        
        # 4. Data Gaps
        gaps_data = []
        for sensor_name, quality in self.report['data_quality'].items():
            for gap in quality['data_gaps']:
                gaps_data.append({
                    'Sensor': sensor_name,
                    'Gap Start': gap['start'],
                    'Gap End': gap['end'],
                    'Duration (seconds)': gap['duration_seconds'],
                    'Duration (minutes)': gap['duration_seconds'] / 60
                })
        
        if gaps_data:
            df_gaps = pd.DataFrame(gaps_data)
            df_gaps.to_csv(self.output_dir / '04_Data_Gaps.csv', index=False)
            print(f"  ✓ Data Gaps CSV: 04_Data_Gaps.csv")
        else:
            print(f"  ✓ No data gaps found")
        
        # 5. Anomalies Summary
        anomaly_data = []
        for sensor_name, anomaly_info in self.report['anomalies'].items():
            anomaly_data.append({
                'Sensor': sensor_name,
                'Anomaly Count': anomaly_info['count'],
                'Percentage': anomaly_info['percentage']
            })
        
        df_anomalies = pd.DataFrame(anomaly_data)
        df_anomalies.to_csv(self.output_dir / '05_Anomalies_Summary.csv', index=False)
        print(f"  ✓ Anomalies CSV: 05_Anomalies_Summary.csv")
    
    def create_summary_csv(self):
        """Create comprehensive summary CSV"""
        summary_data = []
        
        for sensor_name in self.report['data_quality'].keys():
            quality = self.report['data_quality'][sensor_name]
            anomaly = self.report['anomalies'].get(sensor_name, {})
            
            summary_data.append({
                'Sensor': sensor_name,
                'Site ID': self.report['metadata']['site_id'],
                'Box ID': self.report['metadata']['box_id'],
                'Total Records': quality['total_records'],
                'Quality Score': quality['quality_score'],
                'Missing Values': quality['missing_values'],
                'Data Gaps': len(quality['data_gaps']),
                'Anomaly Count': anomaly.get('count', 0),
                'Anomaly Percentage': anomaly.get('percentage', 0),
                'Mean Value': quality['value_stats']['mean'],
                'Std Deviation': quality['value_stats']['std'],
                'Min Value': quality['value_stats']['min'],
                'Max Value': quality['value_stats']['max'],
                'Start Time': quality['time_span']['start'],
                'End Time': quality['time_span']['end'],
                'Duration Hours': quality['time_span']['duration_hours']
            })
        
        df_summary = pd.DataFrame(summary_data)
        df_summary.to_csv(self.output_dir / '00_Complete_Summary.csv', index=False)
        print(f"  ✓ Complete Summary CSV: 00_Complete_Summary.csv")


if __name__ == "__main__":
    import sys
    
    json_path = sys.argv[1] if len(sys.argv) > 1 else "output/analysis_report.json"
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output"
    
    converter = ReportConverter(json_path, output_dir)
    converter.convert_all()
    
    print("\n✅ Report conversion complete!")
