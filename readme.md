# Online Bookstore Scraper & Analyzer 📚

An automated Python data pipeline that scrapes product data from a sandbox bookstore, handles pagination, converts currencies, and identifies high-value items.

## 🎯 Project Objectives
1. **Web Scraping:** Extract data for 1,000 books across 50 pages (handling pagination logic).
2. **Data Transformation:** Convert raw currency from GBP (£) to USD ($) based on exchange rates.
3. **Insight Generation:** Identify "Best Value" books (5-Star Rating with below-average price).

## 🛠️ Tech Stack
- **Python 3.x**
- **Playwright** (Automated browsing & pagination handling)
- **Pandas** (Data cleaning, currency conversion, filtering)
- **OpenPyXL** (Excel export)

## 📂 Project Structure
- `main.py`: Scraper script that navigates through 50 pages to collect Title, Price, Rating, and Availability.
- `analysis.py`: script to clean data, convert ratings (Text to Int), convert currency (GBP to USD), and filter recommendations.
- `RESULTS/`: Output folder containing raw data and the final "Best Value Recommendations" Excel file.

## 🚀 How to Run
1. **Clone this repository**
2. **Install Requirements:**
   ```bash
   pip install -r requirements.txt
   playwright install