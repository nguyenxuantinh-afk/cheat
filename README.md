# Facebook Auto-Reply Bot using Selenium

This Python script automates replying to a specific Facebook comment using Selenium. It is designed for educational purposes to demonstrate browser automation.

**DISCLAIMER:** Automating social media interactions is against Facebook's Terms of Service. Use this script at your own risk. The author is not responsible for any account restrictions, blocks, or other consequences. **It is strongly recommended to use a secondary, non-personal account for testing.**

## Features

-   Launches Chrome and navigates to a specific Facebook comment.
-   Injects session cookies from a local file to bypass manual login.
-   Pauses for a one-time manual login if cookies are not found.
-   Posts a pre-configured reply to the target comment.
-   Includes random, human-like delays between actions.
-   Optional auto-loop mode to re-run the script periodically.
-   Safe stop mechanism using a `STOP.txt` file or Keyboard Interrupt (Ctrl+C).

## Prerequisites

1.  **Python 3.6+**: Make sure you have a recent version of Python installed. You can download it from [python.org](https://www.python.org/downloads/).
2.  **Google Chrome**: The script uses Chrome, so you need to have it installed.
3.  **ChromeDriver**: `webdriver-manager` handles this automatically, so no manual installation is needed.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the required Python packages:**
    ```bash
    pip install -r requirements.txt
    ```

## Configuration

1.  **Create a `.env` file:**
    Duplicate the `.env.example` file and rename it to `.env`.

    ```bash
    cp .env.example .env
    ```

2.  **Fill in the `.env` file with your details:**

    -   `COMMENT_PERMALINK`: The full URL of the Facebook comment you want to reply to.
        -   To get this, find the comment, click the timestamp (e.g., "5m ago", "Just now"), and copy the URL from your browser's address bar.
    -   `REPLY_TEXT`: The message you want to post.
    -   `COOKIE_FILE`: The name of the file to store your session cookies. Defaults to `cookies.json`.
    -   `AUTO_LOOP`: Set to `true` to run the bot in a loop.
    -   `LOOP_DELAY_MINUTES`: The number of minutes to wait between replies in loop mode.

## How to Use

### First-Time Run (Manual Login)

On the first run, the bot needs to save your session cookies.

1.  **Run the main script:**
    ```bash
    python auto_reply_selenium.py
    ```

2.  A Chrome window will open and navigate to Facebook.
3.  The script will pause with a message: `Could not load cookies. Please log in manually.`
4.  **Log in to your Facebook account manually** in the opened browser window.
5.  After you successfully log in, **return to the terminal and press Enter**.
6.  The script will then save your session cookies and proceed with the auto-reply.

### Subsequent Runs

Once `cookies.json` is created, the bot will use it to log in automatically.

1.  **Run the script again:**
    ```bash
    python auto_reply_selenium.py
    ```

2.  The bot will now load the cookies, navigate to the `COMMENT_PERMALINK`, and post the `REPLY_TEXT`.

### How to Stop the Bot

-   **Keyboard Interrupt**: Press `Ctrl+C` in the terminal where the script is running.
-   **Safe Stop File**: Create an empty file named `STOP.txt` in the same directory as the script. The bot will check for this file before each run (in loop mode) and exit gracefully if it finds it.

## Security and Best Practices

-   **NEVER share your `cookies.json` file or `.env` file.** These files contain sensitive session data. The `.gitignore` file is already configured to ignore them.
-   **Do not use your main Facebook account.** Automation can lead to rate-limiting or account suspension. Always use a test account.
-   **DOM Selectors**: Facebook frequently updates its website structure. The CSS selectors used to find the reply box (`div[aria-label='Write a reply']`) may break. If the script fails, you may need to inspect the page and update the selector in `auto_reply_selenium.py`.

## Example Cookie JSON Format

For reference, the `cookies.json` file will look something like this (placeholders used):

```json
[
    {
        "domain": ".facebook.com",
        "expirationDate": 1672531199,
        "hostOnly": false,
        "httpOnly": true,
        "name": "c_user",
        "path": "/",
        "sameSite": "no_restriction",
        "secure": true,
        "session": false,
        "storeId": "0",
        "value": "YOUR_USER_ID"
    },
    {
        "domain": ".facebook.com",
        "expirationDate": 1672531199,
        "hostOnly": false,
        "httpOnly": true,
        "name": "xs",
        "path": "/",
        "sameSite": "no_restriction",
        "secure": true,
        "session": false,
        "storeId": "0",
        "value": "YOUR_SESSION_TOKEN"
    }
]
```
