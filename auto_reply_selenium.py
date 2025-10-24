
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
COOKIE_FILE = os.getenv("COOKIE_FILE", "cookies.json")
AUTO_LOOP = os.getenv("AUTO_LOOP", "false").lower() == "true"
LOOP_DELAY_MINUTES = int(os.getenv("LOOP_DELAY_MINUTES", 5))

# --- Safety Stop ---
# Create a file named STOP.txt in the same directory to safely stop the bot.
STOP_FILE = "STOP.txt"

def human_delay(min_seconds=2, max_seconds=8):
    """Waits for a random duration to mimic human behavior."""
    time.sleep(random.uniform(min_seconds, max_seconds))

def parse_prompt(prompt_text):
    """Parses the rules from the prompt string in the config."""
    rules = {
        "sad_keywords": [],
        "empathetic_replies": [],
        "openers": [],
        "ctas": [],
        "emojis": []
    }

    lines = prompt_text.split('\\n')

    for i, line in enumerate(lines):
        if "'meninggal', 'sedih'" in line:
            rules["sad_keywords"] = [kw.strip().strip("'") for kw in line.split("seperti: ")[1].split(',')]
        elif "Contoh:" in line:
            # Empathetic replies are on the lines following "Contoh:"
            for reply_line in lines[i+1:]:
                if reply_line.strip().startswith('-'):
                    rules["empathetic_replies"].append(reply_line.strip().lstrip('- ').strip("'"))
                else:
                    break # Stop when we're past the examples
        elif "Gunakan salah satu pembuka acak seperti:" in line:
            openers_str = line.split("seperti: ")[1]
            rules["openers"] = [op.strip().strip("'") for op in openers_str.split(',')]
        elif "Tambahkan 1–2 emoji lucu" in line:
            emoji_str = line.split('(')[1].split(')')[0]
            rules["emojis"] = list(emoji_str)
        elif "Sisipkan ajakan halus ke beranda seperti:" in line:
             for cta_line in lines[i+1:]:
                if cta_line.strip().startswith('-'):
                    rules["ctas"].append(cta_line.strip().lstrip('- ').strip("'"))
                else:
                    break
    return rules

def generate_reply(comment_text):
    """Generates a reply based on the comment text and rules in config.json."""
    try:
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return "Thanks for your comment!" # Default reply

    prompt_text = config.get("actions", [{}])[0].get("prompt", "")
    rules = parse_prompt(prompt_text)

    is_sad_comment = any(keyword in comment_text.lower() for keyword in rules["sad_keywords"])

    if is_sad_comment:
        return random.choice(rules["empathetic_replies"])
    else:
        opener = random.choice(rules["openers"])
        call_to_action = random.choice(rules["ctas"])
        num_emojis = random.randint(1, 2)
        selected_emojis = "".join(random.sample(rules["emojis"], num_emojis))

        # Recreate the example format from the prompt
        return f"{opener}, {call_to_action} {selected_emojis}"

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

        # --- Extract Comment Text ---
        # This selector is highly likely to change. Update if Facebook changes its DOM structure.
        # It's designed to find the main comment text on a permalink page.
        comment_text_selector = "div[data-ad-preview='message']"  # This is a guess, might need refinement
        comment_text = ""
        try:
            comment_element = driver.find_element(By.CSS_SELECTOR, comment_text_selector)
            comment_text = comment_element.text
            print(f"Found comment: '{comment_text}'")
        except Exception as e:
            print(f"Error finding the comment text: {e}")
            print("Could not extract comment text. The DOM structure of Facebook might have changed.")

        # --- Generate and Post Reply ---
        reply_text = generate_reply(comment_text)

        # This selector is likely to change. Update if Facebook changes its DOM structure.
        reply_box_selector = "div[aria-label='Write a reply...']"

        try:
            reply_box = driver.find_element(By.CSS_SELECTOR, reply_box_selector)
            reply_box.click()
            human_delay()
            reply_box.send_keys(reply_text)
            human_delay()
            reply_box.send_keys(webdriver.common.keys.Keys.ENTER)
            print(f"Successfully replied: {reply_text}")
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
    if not COMMENT_PERMALINK:
        print("Error: COMMENT_PERMALINK must be set in your .env file.")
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
