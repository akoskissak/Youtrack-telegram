# YouTrack integration with Telegram

Hello! This is **NotiBoti**, a simple Python Telegram bot I built to make a bridge between YouTrack and Telegram. It runs on a single thread using the `JobQueue` for scheduled tasks.

This bot performs two main functions:

1.  **Notifications:** It periodically checks YouTrack for recently updated issues relevant to me and sends formatted updates to Telegram.
2.  **Issue Creation:** It allows me to create new YouTrack issues quickly using a simple Telegram command.

---

To run my bot, follow these steps.

## 1. Clone this repository and install the necessary dependencies from the `requirements.txt` file.

```bash
# Clone the repository
git clone <YOUR_REPOSITORY_URL>
cd <your-project-folder>

# Install required packages
pip install -r requirements.txt
```

## 2. Configuration (config.json)

The bot requires a `config.json` file in the main folder to store sensitive API keys and configuration settings.

## 3. Running the Bot

Start the main Python script:

```bash
python main.py
```

## Usage

### 1. Start a Chat with the Bot

Open Telegram and search for **[@NotikaBotika_bot](https://t.me/NotikaBotika_bot)**.  
Click **Start** to begin chatting with the bot.

---

### 2. Identify Your Chat ID

Before receiving notifications, the bot needs to know where to send them.

1. Run the bot (`python main.py`).
2. In your Telegram chat with the bot, type:
   `/chatid`

3. The bot will reply with the necessary number. Copy this number and paste it into the CHAT_ID field in your `config.json`. Restart the bot after updating the config.

---

### 3. Create an Issue

Use the `/create` command followed by the issue summary.

Example: `/create Youtrack fix`

The bot will confirm the issue creation and return its ID and title.

---

### 4. Recieve notifications

The bot automatically checks _YouTrack_ for updates and sends formatted messages using **Markdown** styling.

Example notification:

**DEMO-1** – My new issue summary  
**Status**: In Progress  
**Assignee**: Akos  
**Description**: _The full description text, shortened to 200 characters for readability..._
