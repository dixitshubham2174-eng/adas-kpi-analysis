# ADAS KPI Analysis Tool

A Streamlit-based web application for analyzing ADAS (Advanced Driver Assistance Systems) Key Performance Indicators (KPIs) from MF4 data files.

## Features

- **KPI Selection**: Interactive selection of ADAS features and KPIs
- **Data Processing**: Process MF4 files and extract relevant signals
- **KPI Computation**: Calculate various ADAS KPIs including:
  - ACC (Adaptive Cruise Control)
  - iACC (Intelligent ACC)
  - LCF (Lane Centering Function)
  - SPA (Speed Assist)
  - ALCA (Active Lane Change Assist)
  - LKA (Lane Keeping Assist)
  - LDW (Lane Departure Warning)
  - TSR (Traffic Sign Recognition)
  - HBA (High Beam Assist)
- **Data Visualization**: Interactive plots using Plotly
- **Export**: Save results to Excel format

## Requirements

- Python 3.7 or higher
- See `requirements.txt` for package dependencies

## Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd can
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit application:

```bash
streamlit run main.py
```

The application will open in your default web browser, typically at `http://localhost:8501`.

## Project Structure

```
can/
├── main.py                 # Main Streamlit application
├── adas_kpi_mappings.py    # KPI definitions and feature mappings
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── Events.csv             # Event data (if applicable)
├── Refer/                 # Reference documentation
│   └── FOT script.txt
└── .gitignore            # Git ignore rules
```

## Data Files

- **MF4 Files**: Input data files from measurement systems (excluded from git by default)
- **Excel Files**: Output reports (excluded from git by default)
- **CSV Files**: Event and metadata files

## Notes

- Large binary files (`.MF4`, `.xlsx`, `.zip`) are excluded from version control by default
- The application processes MF4 files using the `asammdf` library
- Results can be exported to Excel format compatible with the master ADAS report template

## License

[Add your license here]

## Contributing

[Add contribution guidelines if applicable]

