# Do NFL Players Perform Better After Getting Paid?

**Caroline Ferrin**  
**IST 356 – Final Project**

## Project Description

This project examines how NFL player performance changes after
signing a new contract. The data pipeline combines historical NFL
player statistics and contract information to compare performance
across two regular seasons before and two regular seasons after
a contract is signed, excluding the signing season.

The analysis focuses on quarterbacks, running backs, wide receivers,
and tight ends. Player performance is measured using points per
reception (PPR) fantasy points per game.

An interactive Streamlit dashboard allows users to explore
overall performance, individual player performance, player
comparisons, and performance rankings. This project is intended
for NFL fans and individuals interested in sports analytics and
player performance.

## Data Sources

Both datasets were acquired using the nflreadr package in R
and exported as CSV files for processing in Python.

- **NFL Player Statistics:** Regular-season player statistics
  from 2016 through 2025.
- **NFL Contracts:** Historical NFL contract information,
  filtered to contracts signed between 2018 and 2023.

Source: https://nflreadr.nflverse.com/

The final analysis dataset contains 555 contract records
across 324 unique players and four offensive positions.

## Project Structure

| File or Folder | Description |
|---|---|
| `code/acquire.py` | Loads the original datasets. |
| `code/clean.py` | Cleans and filters player and contract data. |
| `code/analysis.py` | Merges datasets, calculates performance metrics, and exports results. |
| `code/app_data.py` | Contains shared dashboard functions and data loading. |
| `code/charts.py` | Contains reusable visualization functions. |
| `code/project.py` | Streamlit dashboard homepage. |
| `code/pages/` | Additional interactive dashboard pages. |
| `cache/` | Original and processed CSV datasets. |
| `tests/` | Unit tests and smoke tests. |
| `requirements.txt` | Required Python packages. |

## Installation

Open the repository in GitHub Codespaces or clone the
repository to your local environment.

Install the required Python packages:

```bash
pip install -r requirements.txt
```

All commands should be run from the repository root.

## Running the Data Pipeline

The pipeline uses the following original datasets:

- `cache/NFL_Player_Stats.csv`
- `cache/NFL_Contracts.csv`

### Step 1: Acquire Data

```bash
python code/acquire.py
```

Loads the original player statistics and contract datasets.

### Step 2: Clean Data

```bash
python code/clean.py
```

Filters the datasets to relevant positions and years,
removes duplicate records, and handles missing values.

### Step 3: Analyze Data

```bash
python code/analysis.py
```

Merges player statistics with contract information, calculates
performance metrics, identifies eligible contracts, and
compares performance before and after signing.

The pipeline generates two output files:

- `cache/NFL_Contract_Analysis.csv`
- `cache/NFL_Contract_Seasons.csv`

### Step 4: Launch the Dashboard

```bash
streamlit run code/project.py
```

Open the Streamlit application in your browser.

## Dashboard Features

- **Home:** Research question and project overview.
- **Data Overview:** Summary of the datasets and their composition.
- **Interactive Performance Explorer:** Overall performance,
  individual player performance, player comparisons, and rankings.
- **Key Findings:** Main results, conclusions, and limitations.

## Running Tests

Run the following command:

```bash
pytest -v
```

The project includes eight tests that verify data cleaning,
performance calculations, contract eligibility, pipeline
execution, and dashboard homepage functionality.

All eight tests passed in the GitHub Codespaces environment.

## Key Findings

- Average PPR fantasy points per game decreased from
  8.00 before signing to 7.03 after signing.
- Overall average performance decreased by approximately 12.2%.
- 62.5% of contract records were associated with declining
  performance.
- All four positions experienced an average decline.
- Running backs experienced the largest average decline,
  while tight ends experienced the smallest.

## Limitations

Player performance may be influenced by injuries, age,
playing time, team changes, and other external factors.
Additionally, players must have two seasons of data before
and after signing to be included in the analysis. Some
players also appear in multiple contract records.

The results demonstrate an association between contract
signing and performance changes, rather than causation.

## AI Use Statement

ChatGPT was used throughout this project to assist with
planning the data pipeline, generating and debugging Python
code, developing Streamlit visualizations, creating tests,
and organizing documentation.

I reviewed and tested the generated code throughout the
development process and made changes based on my project
goals, data outputs, and dashboard functionality. AI was
also used to help identify errors and improve the organization
and usability of the final product.