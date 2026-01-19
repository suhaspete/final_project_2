"""
Data Extraction Module
======================
This module demonstrates XML parsing and data extraction from Aircraft Maintenance Manual (AMM) data.

Key Responsibilities Demonstrated:
- Parsing semi-structured data formats (XML)
- Extracting relevant technical information
- Handling complex nested data structures

Author: Technical Data Automation Engineer Candidate
"""

from bs4 import BeautifulSoup
import pandas as pd
import json
from pathlib import Path


class AMMDataExtractor:
    """
    Extracts and parses Aircraft Maintenance Manual data from XML format.
    
    This class demonstrates proficiency in:
    - XML parsing using Beautiful Soup
    - Data extraction from semi-structured formats
    - Transformation of raw data into structured formats
    """
    
    def __init__(self, xml_file_path):
        """
        Initialize the extractor with an XML file path.
        
        Args:
            xml_file_path (str): Path to the AMM XML file
        """
        self.xml_file_path = xml_file_path
        self.soup = None
        self.extracted_data = []
        
    def load_xml(self):
        """
        Load and parse the XML file using Beautiful Soup.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            with open(self.xml_file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                self.soup = BeautifulSoup(content, 'lxml-xml')
            print(f"✓ Successfully loaded XML file: {self.xml_file_path}")
            return True
        except Exception as e:
            print(f"✗ Error loading XML file: {e}")
            return False
    
    def extract_maintenance_tasks(self):
        """
        Extract all maintenance tasks from the AMM XML.
        
        This method demonstrates:
        - Navigating complex XML structures
        - Extracting nested data elements
        - Handling optional fields gracefully
        
        Returns:
            list: List of dictionaries containing task data
        """
        if not self.soup:
            print("✗ XML not loaded. Call load_xml() first.")
            return []
        
        tasks = self.soup.find_all('MaintenanceTask')
        print(f"Found {len(tasks)} maintenance tasks")
        
        for task in tasks:
            task_data = {
                'task_id': task.get('id'),
                'task_number': self._safe_extract(task, 'TaskNumber'),
                'ata_chapter': self._safe_extract(task, 'ATA'),
                'system': self._safe_extract(task, 'System'),
                'subsystem': self._safe_extract(task, 'Subsystem'),
                'title': self._safe_extract(task, 'Title'),
                'description': self._safe_extract(task, 'Description'),
                'task_type': self._safe_extract(task, 'TaskType'),
                'criticality': self._safe_extract(task, 'Criticality'),
                'estimated_man_hours': float(self._safe_extract(task, 'EstimatedManHours', '0')),
                'skill_level': self._safe_extract(task, 'SkillLevel'),
            }
            
            # Extract interval information
            interval = task.find('Interval')
            if interval:
                task_data['interval_flight_hours'] = self._safe_extract(interval, 'FlightHours')
                task_data['interval_flight_cycles'] = self._safe_extract(interval, 'FlightCycles')
                task_data['interval_calendar_months'] = self._safe_extract(interval, 'CalendarMonths')
            
            # Extract tools (multiple items)
            tools = task.find_all('Tool')
            task_data['tools'] = [tool.text.strip() for tool in tools]
            task_data['tool_count'] = len(tools)
            
            # Extract references (multiple items)
            references = task.find_all('Reference')
            task_data['references'] = [ref.text.strip() for ref in references]
            task_data['reference_count'] = len(references)
            
            self.extracted_data.append(task_data)
        
        print(f"✓ Extracted {len(self.extracted_data)} maintenance tasks")
        return self.extracted_data
    
    def _safe_extract(self, parent, tag_name, default=''):
        """
        Safely extract text from an XML tag, returning default if not found.
        
        Args:
            parent: Parent BeautifulSoup element
            tag_name (str): Name of the tag to extract
            default (str): Default value if tag not found
            
        Returns:
            str: Extracted text or default value
        """
        element = parent.find(tag_name)
        return element.text.strip() if element else default
    
    def to_dataframe(self):
        """
        Convert extracted data to a Pandas DataFrame for analysis.
        
        Returns:
            pd.DataFrame: Structured data ready for analysis
        """
        if not self.extracted_data:
            print("✗ No data extracted. Call extract_maintenance_tasks() first.")
            return pd.DataFrame()
        
        df = pd.DataFrame(self.extracted_data)
        print(f"✓ Created DataFrame with {len(df)} rows and {len(df.columns)} columns")
        return df
    
    def save_to_csv(self, output_path):
        """
        Save extracted data to CSV format.
        
        Args:
            output_path (str): Path to save the CSV file
        """
        df = self.to_dataframe()
        if not df.empty:
            # Convert list columns to string for CSV compatibility
            df_copy = df.copy()
            df_copy['tools'] = df_copy['tools'].apply(lambda x: '; '.join(x) if isinstance(x, list) else x)
            df_copy['references'] = df_copy['references'].apply(lambda x: '; '.join(x) if isinstance(x, list) else x)
            
            df_copy.to_csv(output_path, index=False)
            print(f"✓ Saved data to: {output_path}")
    
    def save_to_json(self, output_path):
        """
        Save extracted data to JSON format (preserves nested structures).
        
        Args:
            output_path (str): Path to save the JSON file
        """
        if self.extracted_data:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.extracted_data, f, indent=2, ensure_ascii=False)
            print(f"✓ Saved data to: {output_path}")
    
    def get_summary_statistics(self):
        """
        Generate summary statistics about the extracted data.
        
        Returns:
            dict: Summary statistics
        """
        df = self.to_dataframe()
        if df.empty:
            return {}
        
        summary = {
            'total_tasks': len(df),
            'unique_systems': df['system'].nunique(),
            'criticality_distribution': df['criticality'].value_counts().to_dict(),
            'task_type_distribution': df['task_type'].value_counts().to_dict(),
            'avg_man_hours': df['estimated_man_hours'].mean(),
            'total_man_hours': df['estimated_man_hours'].sum(),
        }
        
        return summary


def main():
    """
    Main execution function demonstrating the complete extraction pipeline.
    """
    print("=" * 60)
    print("Aircraft Maintenance Data Extraction Pipeline")
    print("=" * 60)
    
    # Initialize extractor
    xml_path = Path('data/raw/sample_amm_data.xml')
    extractor = AMMDataExtractor(xml_path)
    
    # Load and extract data
    if extractor.load_xml():
        extractor.extract_maintenance_tasks()
        
        # Save in multiple formats
        Path('data/processed').mkdir(parents=True, exist_ok=True)
        extractor.save_to_csv('data/processed/maintenance_tasks.csv')
        extractor.save_to_json('data/processed/maintenance_tasks.json')
        
        # Display summary
        summary = extractor.get_summary_statistics()
        print("\n" + "=" * 60)
        print("EXTRACTION SUMMARY")
        print("=" * 60)
        for key, value in summary.items():
            print(f"{key}: {value}")
        
        print("\n✓ Data extraction completed successfully!")
        print("✓ Processed data saved to: data/processed/")


if __name__ == "__main__":
    main()
