
import os
import json

def load_cookies(driver, cookie_path):
    """
    Loads cookies from a JSON file into the web driver.

    Args:
        driver: The Selenium WebDriver instance.
        cookie_path (str): The path to the cookies.json file.

    Returns:
        bool: True if cookies were loaded successfully, False otherwise.
    """
    if not os.path.exists(cookie_path):
        print(f"Cookie file not found at: {cookie_path}")
        return False

    try:
        with open(cookie_path, 'r') as f:
            cookies = json.load(f)

        # Selenium can only add cookies for the current domain.
        # It's best to navigate to the domain before adding cookies.
        driver.get("https://www.facebook.com")
        for cookie in cookies:
            # Ensure required keys are present.
            if 'name' in cookie and 'value' in cookie:
                driver.add_cookie(cookie)

        print("Successfully loaded cookies.")
        # Refresh the page to apply the session.
        driver.refresh()
        return True

    except Exception as e:
        print(f"Error loading cookies: {e}")
        return False

def save_cookies(driver, cookie_path):
    """
    Saves the current session cookies to a JSON file.

    Args:
        driver: The Selenium WebDriver instance.
        cookie_path (str): The path to save the cookies.json file.
    """
    try:
        cookies = driver.get_cookies()
        with open(cookie_path, 'w') as f:
            json.dump(cookies, f, indent=4)
        print(f"Cookies saved successfully to: {cookie_path}")
    except Exception as e:
        print(f"Error saving cookies: {e}")
