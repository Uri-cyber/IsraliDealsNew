"""
Data Manager Module
Handles storage and retrieval of competitor data, analysis results, and reports
"""

import json
import csv
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd


class DataManager:
    """Manages data storage and retrieval for the dashboard"""

    def __init__(self, base_dir: str = "data"):
        self.base_dir = Path(base_dir)
        self.competitors_dir = self.base_dir / "competitors"
        self.analysis_dir = self.base_dir / "analysis"
        self.reports_dir = self.base_dir / "reports"

        # Create directories if they don't exist
        for directory in [self.competitors_dir, self.analysis_dir, self.reports_dir]:
            directory.mkdir(parents=True, exist_ok=True)

    def save_competitor_data(self, competitor_name: str, data: Dict[str, Any]) -> str:
        """
        Save competitor data with timestamp

        Args:
            competitor_name: Name of the competitor
            data: Dictionary containing competitor data

        Returns:
            Path to the saved file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = competitor_name.replace(" ", "_").replace("/", "_")

        # Save as JSON
        json_file = self.competitors_dir / f"{safe_name}_{timestamp}.json"
        data_with_metadata = {
            "competitor": competitor_name,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }

        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data_with_metadata, f, indent=2, ensure_ascii=False)

        # Also save as CSV for easy viewing
        if "products" in data and data["products"]:
            csv_file = self.competitors_dir / f"{safe_name}_{timestamp}.csv"
            self._save_products_to_csv(data["products"], csv_file)

        return str(json_file)

    def _save_products_to_csv(self, products: List[Dict], csv_file: Path):
        """Save products list to CSV"""
        if not products:
            return

        # Get all unique keys from all products
        all_keys = set()
        for product in products:
            all_keys.update(product.keys())

        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=sorted(all_keys))
            writer.writeheader()
            writer.writerows(products)

    def get_competitor_data(self, competitor_name: Optional[str] = None,
                           days_back: int = 7) -> List[Dict[str, Any]]:
        """
        Retrieve competitor data from the last N days

        Args:
            competitor_name: Optional specific competitor name
            days_back: Number of days to look back

        Returns:
            List of competitor data entries
        """
        cutoff_date = datetime.now() - timedelta(days=days_back)
        data_entries = []

        for json_file in self.competitors_dir.glob("*.json"):
            # Check file modification time
            file_time = datetime.fromtimestamp(json_file.stat().st_mtime)
            if file_time < cutoff_date:
                continue

            # Filter by competitor name if specified
            if competitor_name:
                safe_name = competitor_name.replace(" ", "_").replace("/", "_")
                if not json_file.stem.startswith(safe_name):
                    continue

            with open(json_file, 'r', encoding='utf-8') as f:
                data_entries.append(json.load(f))

        # Sort by timestamp
        data_entries.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        return data_entries

    def save_analysis(self, analysis_type: str, analysis_data: Dict[str, Any]) -> str:
        """
        Save AI analysis results

        Args:
            analysis_type: Type of analysis (e.g., 'market_gaps', 'pricing')
            analysis_data: Analysis results

        Returns:
            Path to the saved file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = self.analysis_dir / f"{analysis_type}_{timestamp}.json"

        data_with_metadata = {
            "analysis_type": analysis_type,
            "timestamp": datetime.now().isoformat(),
            "results": analysis_data
        }

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data_with_metadata, f, indent=2, ensure_ascii=False)

        return str(file_path)

    def get_latest_analysis(self, analysis_type: str) -> Optional[Dict[str, Any]]:
        """Get the most recent analysis of a specific type"""
        matching_files = list(self.analysis_dir.glob(f"{analysis_type}_*.json"))

        if not matching_files:
            return None

        # Get the most recent file
        latest_file = max(matching_files, key=lambda p: p.stat().st_mtime)

        with open(latest_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_report(self, report_data: Dict[str, Any]) -> str:
        """
        Save weekly report

        Args:
            report_data: Report content

        Returns:
            Path to the saved file
        """
        timestamp = datetime.now().strftime("%Y%m%d")
        file_path = self.reports_dir / f"weekly_report_{timestamp}.json"

        report_with_metadata = {
            "report_date": datetime.now().isoformat(),
            "report_type": "weekly",
            "content": report_data
        }

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(report_with_metadata, f, indent=2, ensure_ascii=False)

        # Also create a markdown version
        md_file = self.reports_dir / f"weekly_report_{timestamp}.md"
        self._create_markdown_report(report_data, md_file)

        return str(file_path)

    def _create_markdown_report(self, report_data: Dict[str, Any], md_file: Path):
        """Create markdown version of the report"""
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(f"# Weekly Competitor Analysis Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%B %d, %Y')}\n\n")

            for section, content in report_data.items():
                f.write(f"## {section}\n\n")
                if isinstance(content, list):
                    for item in content:
                        f.write(f"- {item}\n")
                elif isinstance(content, dict):
                    for key, value in content.items():
                        f.write(f"### {key}\n{value}\n\n")
                else:
                    f.write(f"{content}\n\n")

    def get_all_reports(self) -> List[Dict[str, Any]]:
        """Get all saved reports"""
        reports = []

        for json_file in self.reports_dir.glob("*.json"):
            with open(json_file, 'r', encoding='utf-8') as f:
                reports.append(json.load(f))

        reports.sort(key=lambda x: x.get('report_date', ''), reverse=True)
        return reports

    def get_competitor_dataframe(self, days_back: int = 30) -> pd.DataFrame:
        """
        Get all competitor data as a pandas DataFrame

        Args:
            days_back: Number of days to look back

        Returns:
            DataFrame with all competitor products
        """
        all_products = []
        data_entries = self.get_competitor_data(days_back=days_back)

        for entry in data_entries:
            competitor = entry.get('competitor', 'Unknown')
            timestamp = entry.get('timestamp', '')
            products = entry.get('data', {}).get('products', [])

            for product in products:
                product_copy = product.copy()
                product_copy['competitor'] = competitor
                product_copy['scraped_date'] = timestamp
                all_products.append(product_copy)

        if not all_products:
            return pd.DataFrame()

        return pd.DataFrame(all_products)

    def cleanup_old_data(self, retention_days: int = 90):
        """
        Remove data older than retention period

        Args:
            retention_days: Number of days to retain data
        """
        cutoff_date = datetime.now() - timedelta(days=retention_days)

        for directory in [self.competitors_dir, self.analysis_dir]:
            for file in directory.glob("*"):
                file_time = datetime.fromtimestamp(file.stat().st_mtime)
                if file_time < cutoff_date:
                    file.unlink()
                    print(f"Deleted old file: {file}")
