"""
Data Transformation Module
===========================
This module transforms raw extracted data into structured, analysis-ready formats.

Key Responsibilities Demonstrated:
- Converting unstructured data into organized formats
- Data cleaning and normalization
- Feature engineering for ML pipelines

Author: Technical Data Automation Engineer Candidate
"""

import pandas as pd
import numpy as np
from pathlib import Path
import re


class MaintenanceDataTransformer:
    """
    Transforms raw maintenance data into structured, analysis-ready formats.
    
    Demonstrates:
    - Data cleaning and validation
    - Feature engineering
    - Normalization and standardization
    """
    
    def __init__(self, data_path):
        """
        Initialize transformer with data path.
        
        Args:
            data_path (str): Path to the CSV or JSON file
        """
        self.data_path = data_path
        self.df = None
        self.transformed_df = None
        
    def load_data(self):
        """Load data from CSV or JSON format."""
        try:
            if str(self.data_path).endswith('.csv'):
                self.df = pd.read_csv(self.data_path)
            elif str(self.data_path).endswith('.json'):
                self.df = pd.read_json(self.data_path)
            
            print(f"✓ Loaded {len(self.df)} records from {self.data_path}")
            return True
        except Exception as e:
            print(f"✗ Error loading data: {e}")
            return False
    
    def clean_data(self):
        """
        Clean and validate the data.
        
        Operations:
        - Handle missing values
        - Remove duplicates
        - Validate data types
        - Standardize text fields
        """
        if self.df is None:
            print("✗ No data loaded")
            return False
        
        print("\nCleaning data...")
        initial_rows = len(self.df)
        
        # Remove duplicates
        self.df = self.df.drop_duplicates(subset=['task_number'])
        print(f"  - Removed {initial_rows - len(self.df)} duplicate records")
        
        # Handle missing values
        self.df['description'] = self.df['description'].fillna('')
        self.df['estimated_man_hours'] = pd.to_numeric(self.df['estimated_man_hours'], errors='coerce').fillna(0)
        
        # Standardize text fields (uppercase for consistency)
        text_columns = ['system', 'subsystem', 'task_type', 'criticality', 'skill_level']
        for col in text_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].str.strip().str.title()
        
        print("✓ Data cleaning completed")
        return True
    
    def engineer_features(self):
        """
        Create new features from existing data for ML analysis.
        
        New features:
        - Complexity score based on man-hours and tools
        - Urgency score based on criticality and intervals
        - Task category groupings
        - Text-based features from descriptions
        """
        print("\nEngineering features...")
        
        self.transformed_df = self.df.copy()
        
        # 1. Complexity Score (0-100)
        # Based on man-hours, tool count, and skill level
        self.transformed_df['complexity_score'] = self._calculate_complexity()
        
        # 2. Criticality Score (numeric encoding)
        criticality_map = {'Critical': 3, 'High': 2, 'Medium': 1, 'Low': 0}
        self.transformed_df['criticality_score'] = self.transformed_df['criticality'].map(criticality_map).fillna(0)
        
        # 3. Maintenance Frequency (tasks per year)
        self.transformed_df['annual_frequency'] = self._calculate_annual_frequency()
        
        # 4. Description Length (indicator of task complexity)
        self.transformed_df['description_length'] = self.transformed_df['description'].str.len()
        
        # 5. Description Word Count
        self.transformed_df['description_word_count'] = self.transformed_df['description'].str.split().str.len()
        
        # 6. ATA Chapter Category (major system grouping)
        self.transformed_df['ata_category'] = self.transformed_df['ata_chapter'].apply(self._categorize_ata)
        
        # 7. Task Priority Score (combines criticality and frequency)
        self.transformed_df['priority_score'] = (
            self.transformed_df['criticality_score'] * 0.6 + 
            self.transformed_df['annual_frequency'].clip(0, 10) * 0.4
        )
        
        # 8. Resource Intensity (man-hours * frequency)
        self.transformed_df['resource_intensity'] = (
            self.transformed_df['estimated_man_hours'] * 
            self.transformed_df['annual_frequency']
        )
        
        print(f"✓ Created {8} new engineered features")
        return self.transformed_df
    
    def _calculate_complexity(self):
        """Calculate task complexity score (0-100)."""
        # Normalize man-hours (assume max 10 hours)
        man_hours_norm = (self.df['estimated_man_hours'] / 10).clip(0, 1) * 40
        
        # Tool count contribution
        tool_count_norm = (self.df['tool_count'] / 5).clip(0, 1) * 30
        
        # Skill level contribution
        skill_map = {'Mechanic-A': 10, 'Mechanic-B': 15, 'Avionics-Technician': 20, 'Engine-Specialist': 30}
        skill_score = self.df['skill_level'].map(skill_map).fillna(10)
        
        complexity = man_hours_norm + tool_count_norm + skill_score
        return complexity.clip(0, 100)
    
    def _calculate_annual_frequency(self):
        """Calculate how many times per year a task is performed."""
        frequencies = []
        
        for _, row in self.df.iterrows():
            # Default to once per year if no interval specified
            freq = 1.0
            
            # Calculate based on flight hours (assume 3000 FH/year for typical airline)
            if pd.notna(row.get('interval_flight_hours')):
                fh_interval = float(row['interval_flight_hours'])
                if fh_interval > 0:
                    freq = max(freq, 3000 / fh_interval)
            
            # Calculate based on calendar months
            if pd.notna(row.get('interval_calendar_months')):
                month_interval = float(row['interval_calendar_months'])
                if month_interval > 0:
                    freq = max(freq, 12 / month_interval)
            
            frequencies.append(round(freq, 2))
        
        return pd.Series(frequencies)
    
    def _categorize_ata(self, ata_chapter):
        """Categorize ATA chapters into major system groups."""
        try:
            ata = int(ata_chapter)
            if 20 <= ata <= 29:
                return 'Airframe Systems'
            elif 30 <= ata <= 39:
                return 'Structure'
            elif 40 <= ata <= 49:
                return 'Power Plant'
            elif 50 <= ata <= 59:
                return 'Structure'
            elif 70 <= ata <= 79:
                return 'Power Plant'
            elif 80 <= ata <= 89:
                return 'Airframe Systems'
            else:
                return 'Other'
        except:
            return 'Unknown'
    
    def create_task_categories(self):
        """Group tasks into logical categories for analysis."""
        if self.transformed_df is None:
            print("✗ Run engineer_features() first")
            return
        
        # Create category based on multiple factors
        def categorize_task(row):
            if row['criticality'] == 'Critical':
                return 'Safety-Critical'
            elif row['task_type'] == 'Inspection' and row['criticality_score'] >= 2:
                return 'Critical Inspection'
            elif row['task_type'] == 'Functional Test':
                return 'System Verification'
            elif row['task_type'] == 'Lubrication':
                return 'Preventive Maintenance'
            else:
                return 'Routine Maintenance'
        
        self.transformed_df['task_category'] = self.transformed_df.apply(categorize_task, axis=1)
        print("✓ Created task categories")
    
    def save_transformed_data(self, output_path):
        """Save transformed data to CSV."""
        if self.transformed_df is not None:
            self.transformed_df.to_csv(output_path, index=False)
            print(f"✓ Saved transformed data to: {output_path}")
        else:
            print("✗ No transformed data to save")
    
    def get_transformation_summary(self):
        """Generate summary of transformation results."""
        if self.transformed_df is None:
            return {}
        
        summary = {
            'total_records': len(self.transformed_df),
            'total_features': len(self.transformed_df.columns),
            'avg_complexity_score': round(self.transformed_df['complexity_score'].mean(), 2),
            'avg_priority_score': round(self.transformed_df['priority_score'].mean(), 2),
            'high_priority_tasks': len(self.transformed_df[self.transformed_df['priority_score'] > 2]),
            'total_annual_man_hours': round(self.transformed_df['resource_intensity'].sum(), 2),
        }
        
        return summary


def main():
    """Main execution demonstrating data transformation pipeline."""
    print("=" * 60)
    print("Data Transformation Pipeline")
    print("=" * 60)
    
    # Initialize transformer
    data_path = Path('data/processed/maintenance_tasks.csv')
    transformer = MaintenanceDataTransformer(data_path)
    
    # Execute transformation pipeline
    if transformer.load_data():
        transformer.clean_data()
        transformer.engineer_features()
        transformer.create_task_categories()
        
        # Save results
        output_path = Path('data/processed/transformed_maintenance_tasks.csv')
        transformer.save_transformed_data(output_path)
        
        # Display summary
        summary = transformer.get_transformation_summary()
        print("\n" + "=" * 60)
        print("TRANSFORMATION SUMMARY")
        print("=" * 60)
        for key, value in summary.items():
            print(f"{key}: {value}")
        
        print("\n✓ Data transformation completed successfully!")


if __name__ == "__main__":
    main()
