"""
Pipeline Test & Validation Script
==================================
This script tests and validates the complete pipeline functionality.

Use this to verify everything works before the interview!

Author: Technical Data Automation Engineer Candidate
"""

import sys
from pathlib import Path
import time


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def test_imports():
    """Test that all required packages are installed."""
    print_section("TEST 1: Package Imports")
    
    required_packages = [
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
        ('bs4', 'Beautiful Soup'),
        ('sklearn', 'Scikit-learn'),
        ('networkx', 'NetworkX'),
        ('matplotlib', 'Matplotlib'),
    ]
    
    all_passed = True
    
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {name} - OK")
        except ImportError:
            print(f"  ❌ {name} - MISSING")
            all_passed = False
    
    if all_passed:
        print("\n✅ All required packages are installed!")
        return True
    else:
        print("\n❌ Some packages are missing. Run: pip install -r requirements.txt")
        return False


def test_file_structure():
    """Test that all required files exist."""
    print_section("TEST 2: File Structure")
    
    required_files = [
        'data/raw/sample_amm_data.xml',
        'src/data_extraction.py',
        'src/data_transformation.py',
        'src/nlp_analysis.py',
        'src/ml_pipeline.py',
        'src/knowledge_graph.py',
        'src/genai_insights.py',
        'run_full_pipeline.py',
        'requirements.txt',
        'README.md',
    ]
    
    all_exist = True
    
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} - MISSING")
            all_exist = False
    
    if all_exist:
        print("\n✅ All required files exist!")
        return True
    else:
        print("\n❌ Some files are missing. Check project structure.")
        return False


def test_data_extraction():
    """Test data extraction module."""
    print_section("TEST 3: Data Extraction")
    
    try:
        sys.path.insert(0, 'src')
        from data_extraction import AMMDataExtractor
        
        extractor = AMMDataExtractor('data/raw/sample_amm_data.xml')
        
        # Test loading
        if extractor.load_xml():
            print("  ✅ XML loading - OK")
        else:
            print("  ❌ XML loading - FAILED")
            return False
        
        # Test extraction
        tasks = extractor.extract_maintenance_tasks()
        if len(tasks) > 0:
            print(f"  ✅ Task extraction - OK ({len(tasks)} tasks)")
        else:
            print("  ❌ Task extraction - FAILED")
            return False
        
        # Test DataFrame conversion
        df = extractor.to_dataframe()
        if not df.empty:
            print(f"  ✅ DataFrame conversion - OK ({len(df)} rows)")
        else:
            print("  ❌ DataFrame conversion - FAILED")
            return False
        
        print("\n✅ Data extraction module works correctly!")
        return True
        
    except Exception as e:
        print(f"\n❌ Data extraction test failed: {e}")
        return False


def test_pipeline_execution():
    """Test complete pipeline execution."""
    print_section("TEST 4: Complete Pipeline Execution")
    
    try:
        print("\n  Running complete pipeline...")
        print("  This may take 30-60 seconds...\n")
        
        start_time = time.time()
        
        # Import and run pipeline
        from run_full_pipeline import run_complete_pipeline
        success = run_complete_pipeline()
        
        elapsed = time.time() - start_time
        
        if success:
            print(f"\n✅ Pipeline executed successfully in {elapsed:.2f} seconds!")
            return True
        else:
            print("\n❌ Pipeline execution failed!")
            return False
            
    except Exception as e:
        print(f"\n❌ Pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_output_files():
    """Test that all expected output files were created."""
    print_section("TEST 5: Output Files")
    
    expected_outputs = [
        'data/processed/maintenance_tasks.csv',
        'data/processed/transformed_maintenance_tasks.csv',
        'data/processed/nlp_enhanced_tasks.csv',
        'data/processed/ml_results.json',
        'data/processed/knowledge_graph.json',
        'data/processed/genai_insights.json',
        'data/processed/executive_report.txt',
    ]
    
    all_exist = True
    
    for file_path in expected_outputs:
        path = Path(file_path)
        if path.exists():
            size = path.stat().st_size
            print(f"  ✅ {file_path} ({size:,} bytes)")
        else:
            print(f"  ❌ {file_path} - NOT CREATED")
            all_exist = False
    
    if all_exist:
        print("\n✅ All output files created successfully!")
        return True
    else:
        print("\n❌ Some output files are missing.")
        return False


def test_data_quality():
    """Test the quality of generated data."""
    print_section("TEST 6: Data Quality")
    
    try:
        import pandas as pd
        import json
        
        # Test CSV data
        df = pd.read_csv('data/processed/nlp_enhanced_tasks.csv')
        print(f"  ✅ CSV data loaded: {len(df)} rows, {len(df.columns)} columns")
        
        # Check for required columns
        required_cols = ['task_number', 'system', 'criticality', 'complexity_score']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if not missing_cols:
            print(f"  ✅ All required columns present")
        else:
            print(f"  ❌ Missing columns: {missing_cols}")
            return False
        
        # Test JSON data
        with open('data/processed/ml_results.json', 'r') as f:
            ml_results = json.load(f)
        
        if 'criticality_model' in ml_results:
            accuracy = ml_results['criticality_model'].get('accuracy', 0)
            print(f"  ✅ ML model accuracy: {accuracy:.1%}")
        
        # Test executive report
        with open('data/processed/executive_report.txt', 'r') as f:
            report = f.read()
        
        if len(report) > 100:
            print(f"  ✅ Executive report generated: {len(report):,} characters")
        else:
            print(f"  ❌ Executive report too short")
            return False
        
        print("\n✅ Data quality checks passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Data quality test failed: {e}")
        return False


def run_all_tests():
    """Run all tests and provide summary."""
    print("\n" + "=" * 70)
    print("  AIRCRAFT MAINTENANCE PIPELINE - TEST SUITE")
    print("=" * 70)
    print("\n  This script validates that the complete pipeline works correctly.")
    print("  Run this before your interview to ensure everything is ready!\n")
    
    start_time = time.time()
    
    # Run tests
    tests = [
        ("Package Imports", test_imports),
        ("File Structure", test_file_structure),
        ("Data Extraction", test_data_extraction),
        ("Pipeline Execution", test_pipeline_execution),
        ("Output Files", test_output_files),
        ("Data Quality", test_data_quality),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    elapsed = time.time() - start_time
    
    print_section("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n  Tests Passed: {passed}/{total}")
    print(f"  Execution Time: {elapsed:.2f} seconds\n")
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {test_name}")
    
    print("\n" + "=" * 70)
    
    if passed == total:
        print("\n  🎉 ALL TESTS PASSED! 🎉")
        print("\n  Your pipeline is ready for the interview!")
        print("\n  Next steps:")
        print("    1. Review the executive report: data/processed/executive_report.txt")
        print("    2. Check the visualizations: data/processed/knowledge_graph_viz.png")
        print("    3. Read the presentation guide: docs/PRESENTATION_GUIDE.md")
        print("    4. Practice your demo!")
        print("\n  Good luck! 🚀\n")
        return True
    else:
        print("\n  ⚠️  SOME TESTS FAILED")
        print("\n  Please fix the issues above before the interview.")
        print("  Check the error messages and ensure all dependencies are installed.\n")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
