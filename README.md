# Pharma Papers CLI

A command-line tool to fetch PubMed papers where at least one author is affiliated with a pharmaceutical or biotech company.

## Features
- Fetches papers using PubMed API (via Biopython).
- Supports full PubMed query syntax.
- Outputs CSV with:
  - PubmedID
  - Title
  - Publication Date
  - Non-academic Author(s)
  - Company Affiliation(s)
  - Corresponding Author Email
- Command-line options:
  - `-h` / `--help`: Show help
  - `-d` / `--debug`: Print debug info
  - `-f` / `--file`: Save results to CSV file

## Installation
```bash
poetry install
```

## Usage
```bash
poetry run get-papers-list "cancer immunotherapy" -f results.csv
```
