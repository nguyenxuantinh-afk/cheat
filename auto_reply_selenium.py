
import os
import time
import random
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv
from cookie_inject import load_cookies, save_cookies

# Load environment variables from .env file
load_dotenv()

# Configuration
COMMENT_PERMALINK = os.getenv("COMMENT_PERMALINK")
REPLY_TEXT = os.getenv("REPLY_TEXT")
COOKIE_FILE = os.getenv("COOKIE_FILE", "cookies.json")
AUTO_LOOP = os.getenv("AUTO_LOOP", "false").lower() == "true"
LOOP_DELAY_MINUTES = int(os.getenv("LOOP_DELAY_MINUTES", 5))

# --- Safety Stop ---
# Create a file named STOP.txt in the same directory to safely stop the bot.
STOP_FILE = "STOP.txt"

def human_delay(min_seconds=2, max_seconds=8):
    """Waits for a random duration to mimic human behavior."""
    time.sleep(random.uniform(min_seconds, max_seconds))

def auto_reply():
    """Main function to perform the auto-reply action."""
    if os.path.exists(STOP_FILE):
        print("STOP.txt file found. Exiting.")
        return

    driver = None
    try:
        # --- WebDriver Setup ---
        options = webdriver.ChromeOptions()
        options.add_argument("--disable-notifications")
        driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
        driver.get("https://www.facebook.com")
        human_delay()

        # --- Cookie Injection ---
        if not load_cookies(driver, COOKIE_FILE):
            print("Could not load cookies. Please log in manually.")
            input("After logging in, press Enter in this terminal to save your session cookies...")

            save_cookies(driver, COOKIE_FILE)
            print("Cookies have been saved. Continuing with the current session.")
        else:
            print("Cookies loaded successfully.")

        driver.get(COMMENT_PERMALINK)
        human_delay()

        # --- Find and Reply ---
        # This selector is likely to change. Update if Facebook changes its DOM structure.
        reply_box_selector = "div[aria-label='Write a reply...']"

        try:
            reply_box = driver.find_element(By.CSS_SELECTOR, reply_box_selector)
            reply_box.click()
            human_delay()
            reply_box.send_keys(REPLY_TEXT)
            human_delay()
            reply_box.send_keys(webdriver.common.keys.Keys.ENTER)
            print(f"Successfully replied: {REPLY_TEXT}")
        except Exception as e:
            print(f"Error finding the reply box or sending the message: {e}")
            print("The DOM structure of Facebook might have changed. Please update the CSS selector.")

    except KeyboardInterrupt:
        print("\nScript interrupted by user. Exiting.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    if not all([COMMENT_PERMALINK, REPLY_TEXT]):
        print("Error: COMMENT_PERMALINK and REPLY_TEXT must be set in your .env file.")
    elif AUTO_LOOP:
        while not os.path.exists(STOP_FILE):
            try:
                auto_reply()
                print(f"Waiting for {LOOP_DELAY_MINUTES} minutes before the next run...")
                # Sleep in smaller intervals to allow faster shutdown via STOP.txt
                for i in range(LOOP_DELAY_MINUTES * 60):
                    if os.path.exists(STOP_FILE):
                        print("STOP.txt detected. Shutting down loop.")
                        break
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nLoop interrupted by user. Exiting.")
                break
    else:
        auto_reply()
