"""
NLP Analysis Module
===================
This module applies Natural Language Processing to extract insights from maintenance descriptions.

Key Responsibilities Demonstrated:
- Advanced NLP techniques on technical text
- Pattern extraction and entity recognition
- Text-based insight generation

Author: Technical Data Automation Engineer Candidate
"""

import pandas as pd
import re
from collections import Counter
from pathlib import Path
import json


class MaintenanceNLPAnalyzer:
    """
    Applies NLP techniques to maintenance task descriptions.
    
    Demonstrates:
    - Text preprocessing and tokenization
    - Keyword extraction
    - Pattern identification
    - Technical term extraction
    """
    
    def __init__(self, data_path):
        """Initialize NLP analyzer with data path."""
        self.data_path = data_path
        self.df = None
        self.insights = {}
        
    def load_data(self):
        """Load transformed maintenance data."""
        try:
            self.df = pd.read_csv(self.data_path)
            print(f"✓ Loaded {len(self.df)} records for NLP analysis")
            return True
        except Exception as e:
            print(f"✗ Error loading data: {e}")
            return False
    
    def extract_action_verbs(self):
        """
        Extract action verbs from task descriptions.
        
        This identifies the primary maintenance actions being performed.
        """
        print("\nExtracting action verbs...")
        
        # Common maintenance action verbs
        action_verbs = [
            'inspect', 'check', 'test', 'replace', 'remove', 'install',
            'clean', 'lubricate', 'adjust', 'calibrate', 'measure', 'verify',
            'examine', 'monitor', 'service', 'repair', 'apply', 'ensure',
            'perform', 'document', 'compare', 'record'
        ]
        
        verb_counts = Counter()
        task_verbs = []
        
        for idx, row in self.df.iterrows():
            description = str(row['description']).lower()
            found_verbs = []
            
            for verb in action_verbs:
                if verb in description:
                    verb_counts[verb] += 1
                    found_verbs.append(verb)
            
            task_verbs.append(', '.join(found_verbs) if found_verbs else 'none')
        
        self.df['action_verbs'] = task_verbs
        self.insights['top_action_verbs'] = dict(verb_counts.most_common(10))
        
        print(f"✓ Extracted action verbs from {len(self.df)} tasks")
        print(f"  Top 5 actions: {list(verb_counts.most_common(5))}")
        
        return verb_counts
    
    def extract_components(self):
        """
        Extract aircraft components mentioned in descriptions.
        
        Identifies specific parts and components being maintained.
        """
        print("\nExtracting component mentions...")
        
        # Common aircraft components
        components = [
            'strut', 'hinge', 'pin', 'seal', 'valve', 'pump', 'sensor',
            'actuator', 'bearing', 'blade', 'compressor', 'turbine',
            'generator', 'wire', 'connector', 'panel', 'door', 'gear',
            'hydraulic', 'electrical', 'fuel', 'oil', 'fluid', 'pressure',
            'voltage', 'circuit', 'system'
        ]
        
        component_counts = Counter()
        task_components = []
        
        for idx, row in self.df.iterrows():
            description = str(row['description']).lower()
            title = str(row['title']).lower()
            combined_text = f"{title} {description}"
            
            found_components = []
            for component in components:
                if component in combined_text:
                    component_counts[component] += 1
                    found_components.append(component)
            
            task_components.append(', '.join(found_components) if found_components else 'none')
        
        self.df['mentioned_components'] = task_components
        self.insights['top_components'] = dict(component_counts.most_common(10))
        
        print(f"✓ Extracted components from {len(self.df)} tasks")
        print(f"  Top 5 components: {list(component_counts.most_common(5))}")
        
        return component_counts
    
    def identify_safety_keywords(self):
        """
        Identify safety-related keywords in descriptions.
        
        Flags tasks with safety-critical language.
        """
        print("\nIdentifying safety keywords...")
        
        safety_keywords = [
            'leak', 'damage', 'crack', 'wear', 'corrosion', 'deterioration',
            'failure', 'malfunction', 'anomaly', 'defect', 'fod', 'safety',
            'critical', 'emergency', 'warning', 'caution', 'hazard'
        ]
        
        safety_flags = []
        safety_keyword_counts = Counter()
        
        for idx, row in self.df.iterrows():
            description = str(row['description']).lower()
            title = str(row['title']).lower()
            combined_text = f"{title} {description}"
            
            found_keywords = []
            for keyword in safety_keywords:
                if keyword in combined_text:
                    safety_keyword_counts[keyword] += 1
                    found_keywords.append(keyword)
            
            safety_flags.append(len(found_keywords) > 0)
        
        self.df['has_safety_keywords'] = safety_flags
        self.df['safety_keyword_count'] = [len(str(x).split(', ')) if x != 'none' else 0 
                                            for x in self.df.get('mentioned_components', ['none'] * len(self.df))]
        
        self.insights['safety_keyword_distribution'] = dict(safety_keyword_counts.most_common())
        self.insights['tasks_with_safety_keywords'] = sum(safety_flags)
        
        print(f"✓ Identified {sum(safety_flags)} tasks with safety keywords")
        
        return safety_keyword_counts
    
    def analyze_task_complexity_from_text(self):
        """
        Analyze text complexity indicators.
        
        Uses linguistic features to assess task complexity.
        """
        print("\nAnalyzing text complexity...")
        
        complexity_indicators = []
        
        for idx, row in self.df.iterrows():
            description = str(row['description'])
            
            # Calculate various complexity metrics
            sentence_count = len(re.split(r'[.!?]+', description))
            avg_word_length = sum(len(word) for word in description.split()) / max(len(description.split()), 1)
            technical_term_count = len(re.findall(r'\b[A-Z]{2,}\b', description))  # Acronyms
            
            # Complexity score based on text features
            text_complexity = (
                sentence_count * 0.3 +
                avg_word_length * 0.4 +
                technical_term_count * 0.3
            )
            
            complexity_indicators.append(round(text_complexity, 2))
        
        self.df['text_complexity_score'] = complexity_indicators
        self.insights['avg_text_complexity'] = round(sum(complexity_indicators) / len(complexity_indicators), 2)
        
        print(f"✓ Calculated text complexity scores")
        
        return complexity_indicators
    
    def extract_measurement_references(self):
        """
        Extract references to measurements and specifications.
        
        Identifies tasks requiring precise measurements.
        """
        print("\nExtracting measurement references...")
        
        measurement_patterns = [
            r'\d+\s*(mm|cm|m|inch|ft)',  # Length
            r'\d+\s*(psi|bar|kpa)',       # Pressure
            r'\d+\s*(v|volt|amp)',        # Electrical
            r'\d+\s*(°c|°f|degree)',      # Temperature
            r'\d+\s*(kg|lb|ton)',         # Weight
        ]
        
        has_measurements = []
        
        for idx, row in self.df.iterrows():
            description = str(row['description']).lower()
            
            found_measurement = False
            for pattern in measurement_patterns:
                if re.search(pattern, description):
                    found_measurement = True
                    break
            
            has_measurements.append(found_measurement)
        
        self.df['requires_measurements'] = has_measurements
        self.insights['tasks_requiring_measurements'] = sum(has_measurements)
        
        print(f"✓ Identified {sum(has_measurements)} tasks requiring measurements")
        
        return has_measurements
    
    def generate_task_summaries(self):
        """
        Generate concise summaries of tasks using key extracted features.
        """
        print("\nGenerating task summaries...")
        
        summaries = []
        
        for idx, row in self.df.iterrows():
            summary_parts = []
            
            # Add task type
            summary_parts.append(f"{row['task_type']}")
            
            # Add system
            summary_parts.append(f"on {row['system']}")
            
            # Add criticality if high
            if row.get('criticality_score', 0) >= 2:
                summary_parts.append(f"[{row['criticality']} Priority]")
            
            # Add frequency indicator
            if row.get('annual_frequency', 0) > 2:
                summary_parts.append(f"(Frequent: {row['annual_frequency']:.1f}x/year)")
            
            summary = ' '.join(summary_parts)
            summaries.append(summary)
        
        self.df['task_summary'] = summaries
        print(f"✓ Generated summaries for {len(summaries)} tasks")
        
        return summaries
    
    def save_nlp_results(self, output_path):
        """Save NLP-enhanced data."""
        if self.df is not None:
            self.df.to_csv(output_path, index=False)
            print(f"✓ Saved NLP results to: {output_path}")
    
    def save_insights(self, output_path):
        """Save extracted insights to JSON."""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.insights, f, indent=2, ensure_ascii=False)
        print(f"✓ Saved insights to: {output_path}")
    
    def get_nlp_summary(self):
        """Generate summary of NLP analysis."""
        return {
            'total_tasks_analyzed': len(self.df) if self.df is not None else 0,
            'tasks_with_safety_keywords': self.insights.get('tasks_with_safety_keywords', 0),
            'tasks_requiring_measurements': self.insights.get('tasks_requiring_measurements', 0),
            'avg_text_complexity': self.insights.get('avg_text_complexity', 0),
            'unique_action_verbs': len(self.insights.get('top_action_verbs', {})),
            'unique_components': len(self.insights.get('top_components', {})),
        }


def main():
    """Main execution demonstrating NLP analysis pipeline."""
    print("=" * 60)
    print("NLP Analysis Pipeline")
    print("=" * 60)
    
    # Initialize analyzer
    data_path = Path('data/processed/transformed_maintenance_tasks.csv')
    analyzer = MaintenanceNLPAnalyzer(data_path)
    
    # Execute NLP pipeline
    if analyzer.load_data():
        analyzer.extract_action_verbs()
        analyzer.extract_components()
        analyzer.identify_safety_keywords()
        analyzer.analyze_task_complexity_from_text()
        analyzer.extract_measurement_references()
        analyzer.generate_task_summaries()
        
        # Save results
        analyzer.save_nlp_results('data/processed/nlp_enhanced_tasks.csv')
        analyzer.save_insights('data/processed/nlp_insights.json')
        
        # Display summary
        summary = analyzer.get_nlp_summary()
        print("\n" + "=" * 60)
        print("NLP ANALYSIS SUMMARY")
        print("=" * 60)
        for key, value in summary.items():
            print(f"{key}: {value}")
        
        print("\n✓ NLP analysis completed successfully!")


if __name__ == "__main__":
    main()
