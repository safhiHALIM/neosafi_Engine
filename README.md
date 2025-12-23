# NeoSafi Local Business Lead Engine

A complete automated prospecting system for local B2B businesses.

## 🎯 Overview

This system identifies local businesses using Google Maps data, analyzes their digital presence (website, reviews, ratings), scores them based on potential value, and generates personalized outreach messages.

## 🏗️ Architecture

The project is modularized into the following components:

1.  **Scraper (`modules/scraper.py`)**: Collects business data (Name, Address, Phone, Website, etc.). *Currently runs in Simulation Mode for testing.*
2.  **Analyzer (`modules/analyzer.py`)**: Detects digital needs (No website, low rating, no SSL, etc.).
3.  **Scorer (`modules/scorer.py`)**: Prioritizes leads with a score (0-100).
4.  **Generator (`modules/generator.py`)**: Creates personalized emails, WhatsApp messages, and call scripts.
5.  **Output (`modules/output.py`)**: Saves results to CSV and JSON.

## 🚀 Installation

1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## 💻 Usage

### 🌐 Web Interface (Recommended)

Launch the modern dashboard to control the engine visually:

```bash
streamlit run neosafi_engine/app.py
```

### 📟 CLI Mode

You can run the project from the root directory using one of the following commands:

```bash
python main.py
```

Or, using the module syntax:

```bash
python -m neosafi_engine.main
```

To specify arguments (example):

```bash
python main.py --category "Dentist" --city "Paris" --limit 10
```
or
```bash
python -m neosafi_engine.main --category "Dentist" --city "Paris" --limit 10
```

## 📂 Output

Results are saved in the `neosafi_engine/data/` directory:
- `leads_{city}_{category}.csv`: Spreadsheet compatible format.
- `leads_{city}_{category}.json`: Full data structure.

## ⚠️ Disclaimer

This tool is for educational and legitimate B2B prospecting purposes only. Respect Google Maps Terms of Service and local anti-spam laws (GDPR, CAN-SPAM).
