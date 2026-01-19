# Aircraft Maintenance Data Analysis Pipeline
## Technical Data Automation & AI-Driven Insights Project

### Project Overview
This project demonstrates end-to-end data analysis capabilities for aircraft maintenance documentation, simulating real-world Technical Data scenarios at Airbus Customer Services. It showcases data extraction, transformation, knowledge representation, and AI-driven insights generation.

### Key Features
✅ **XML Data Parsing** - Extract and parse semi-structured Aircraft Maintenance Manual (AMM) data  
✅ **Data Transformation** - Convert unstructured data into structured, analyzable formats  
✅ **NLP Analysis** - Apply natural language processing to extract maintenance patterns  
✅ **ML Insights** - Use machine learning to predict maintenance priorities and anomalies  
✅ **Knowledge Graph** - Build relationships between aircraft systems, tasks, and components  
✅ **GenAI Integration** - Leverage LLMs for intelligent summarization and recommendations  
✅ **Interactive Dashboard** - Visualize insights with a simple web interface  

### Technologies Used
- **Python 3.8+** - Core programming language
- **Beautiful Soup / lxml** - XML parsing and data extraction
- **Pandas** - Data manipulation and transformation
- **Scikit-learn** - Machine learning pipelines
- **spaCy / NLTK** - Natural language processing
- **NetworkX** - Knowledge graph representation
- **Flask** - Web dashboard (optional)
- **Matplotlib/Plotly** - Data visualization

### Project Structure
```
aircraft-maintenance-analysis/
├── data/
│   ├── raw/                    # Sample AMM XML files
│   └── processed/              # Transformed structured data
├── src/
│   ├── data_extraction.py      # XML parsing and extraction
│   ├── data_transformation.py  # Data cleaning and structuring
│   ├── nlp_analysis.py         # NLP processing and insights
│   ├── ml_pipeline.py          # Machine learning models
│   ├── knowledge_graph.py      # Graph-based knowledge representation
│   └── genai_insights.py       # GenAI-powered recommendations
├── notebooks/
│   └── analysis_demo.ipynb     # Jupyter notebook with full analysis
├── dashboard/
│   └── app.py                  # Simple Flask dashboard
├── docs/
│   └── technical_documentation.md
├── requirements.txt
└── README.md
```

### Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Run complete pipeline (recommended)
python run_full_pipeline.py

# Or run individual modules
python src/data_extraction.py
python src/data_transformation.py
python src/nlp_analysis.py
python src/ml_pipeline.py
python src/knowledge_graph.py
python src/genai_insights.py

# Launch web dashboard (optional)
python dashboard/app.py
# Then open http://localhost:5000 in your browser
```
