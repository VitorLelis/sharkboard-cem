# Sharkboard-CEM

A Python-based reporting tool for FPN Circuito Especialista Master. It calculates individual and club rankings using swimming results stored in a PostgreSQL database and generates formatted PDF reports.

## Features

- Retrieves swimming results from a [Sharkboard](https://github.com/VitorLelis/sharkboard) database.
- Calculates rankings for five swimming styles: Freestyle, Backstroke, Breaststroke, Butterfly and Individual Medley.
- Generates individual male and female rankings.
- Calculates complete individual rankings.
- Calculates the overall club ranking.
- Generates PDF reports with customizable club branding, colors and logo.

## Requirements

- Python 3.10+
- PostgreSQL
- Dependencies listed in `requirements.txt`

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/VitorLelis/sharkboard-cem.git
   cd sharkboard-cem
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the project root and configure your database and report settings.

## Configuration

The `.env` file supports the following settings:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database
DB_USER=postgres
DB_PASSWORD=your_password

SEASON=2026/2027
CLUB=Your Club Name

COLOR_PRIMARY=#DC0B15
COLOR_SECONDARY=#302578

LOGO_PATH=assets/logo.png
```

The logo is optional. If `LOGO_PATH` is empty, the file does not exist, or the image is invalid, the report will be generated without a logo.

## Usage

Run the main script:

```bash
python main.py
```

The application will retrieve the swimming data, calculate the rankings and generate the corresponding PDF report.
