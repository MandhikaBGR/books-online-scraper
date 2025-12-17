import asyncio
from playwright.async_api import async_playwright
import pandas as pd
import os
from datetime import datetime

# UPDATED: Output folder set to 'RESULTS'
OUTPUT_FOLDER = 'RESULTS'

async def run():
    print("--- STARTING BOOKS SCRAPER ---")
    
    async with async_playwright() as p:
        # Launch browser
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        # Target URL (Starting at page 1)
        base_url = "http://books.toscrape.com/catalogue/page-1.html"
        print(f"Navigating to: {base_url}")
        await page.goto(base_url, timeout=60000)

        all_books = []
        page_number = 1
        
        while True:
            print(f"Scraping Page {page_number}...")
            
            # Wait for products to load
            await page.wait_for_selector("article.product_pod")
            
            # Get all book elements on current page
            books = await page.locator("article.product_pod").all()
            
            for book in books:
                try:
                    # 1. Extract Title (Use 'title' attribute for full name)
                    title_el = book.locator("h3 a")
                    title = await title_el.get_attribute("title")
                    
                    # 2. Extract Price (Raw Text, e.g., "£51.77")
                    price_el = book.locator("p.price_color")
                    price_raw = await price_el.inner_text()
                    
                    # 3. Extract Rating (Class attribute, e.g., "star-rating Three")
                    rating_el = book.locator("p.star-rating")
                    rating_class = await rating_el.get_attribute("class")
                    # We will parse "Three" to 3 later in analysis script
                    
                    # 4. Extract Availability
                    stock_el = book.locator("p.instock.availability")
                    stock_raw = await stock_el.inner_text()
                    
                    book_data = {
                        "Title": title,
                        "Price_Raw": price_raw,      # Example: £51.77
                        "Rating_Class": rating_class, # Example: star-rating Three
                        "Availability": stock_raw.strip() # Remove extra newlines
                    }
                    all_books.append(book_data)
                    
                except Exception as e:
                    print(f"Error scraping a book on page {page_number}: {e}")
            
            # --- PAGINATION LOGIC ---
            # Check if "Next" button exists
            next_button = page.locator("li.next a")
            
            if await next_button.count() > 0:
                # Click next and wait for load
                await next_button.click()
                page_number += 1
                # Small pause to be polite to the server
                await page.wait_for_timeout(1000) 
            else:
                print("No 'Next' button found. Reached the last page.")
                break
            # ------------------------

        await browser.close()
        
        # --- SAVING DATA ---
        print(f"Total books scraped: {len(all_books)}")
        
        if not os.path.exists(OUTPUT_FOLDER):
            os.makedirs(OUTPUT_FOLDER)
            print(f"Folder '{OUTPUT_FOLDER}' created.")
            
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        
        df = pd.DataFrame(all_books)
        
        # Save Raw Data
        filename = f"raw_books_{timestamp}.csv"
        filepath = os.path.join(OUTPUT_FOLDER, filename)
        
        df.to_csv(filepath, index=False)
        print(f"Success! Raw data saved to: {filepath}")

if __name__ == "__main__":
    asyncio.run(run())