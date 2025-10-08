import json
import requests
import time
from telegram import Bot
from telegram.ext import ApplicationBuilder, CommandHandler


with open("config.json") as conf:
    config = json.load(conf)

YOUTRACK_URL = config["YOUTRACK_URL"]
YOUTRACK_TOKEN = config["YOUTRACK_TOKEN"]
PROJECT_ID = config["PROJECT_ID"]
TELEGRAM_TOKEN = config["TELEGRAM_TOKEN"]
CHAT_ID = config["CHAT_ID"]
CHECK_INTERVAL = config.get("CHECK_INTERVAL", 60)

LAST_CHECK_TIMESTAMP = time.time()
bot = Bot(token=TELEGRAM_TOKEN)

def format_issue_message(issue):
    issue_id = issue.get('idReadable', 'N/A')
    summary = issue.get('summary', 'Nema naslova')
    
    status = 'N/A'
    assignee = 'Unassigned'
    for field in issue.get('customFields', []):
        name = field.get("name")
        value = field.get("value")

        if name == "State" and value:
            status = value.get("name", "N/A")

        elif name == "Assignee" and value:
            assignee = value.get("name", "Unassigned")

    description_full = issue.get('description', '')
    if description_full:
        description_short = description_full[:200]
        if len(description_full) > 200:
            description_short += "..."
    else:
        description_short = "No description yet."        

    msg = (
        f"*{issue_id}* – {summary}\n"
        f"*Status*: {status}\n"
        f"*Assignee*: {assignee}\n"
        f"*Description*: _{description_short}_" 
    )
    return msg

async def fetch_and_send_notifications():
    global LAST_CHECK_TIMESTAMP
    
    time_str = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(LAST_CHECK_TIMESTAMP))

    query = f"updated: {time_str} .. now or created: {time_str} .. now and for: me"
    
    headers = {"Authorization": f"Bearer {YOUTRACK_TOKEN}"}

    fields = "idReadable,summary,description,updated,customFields(name,value(name))"
    
    resp = requests.get(f"{YOUTRACK_URL}/api/issues?query={query}&fields={fields}", headers=headers)
    
    if resp.status_code == 200:
        issues = resp.json()
        latest_timestamp = LAST_CHECK_TIMESTAMP
        
        for issue in issues:
            issue_updated_time = issue.get('updated', 0) / 1000
            
            if issue_updated_time > LAST_CHECK_TIMESTAMP:
                msg = format_issue_message(issue)
                await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")
            
            if issue_updated_time > latest_timestamp:
                latest_timestamp = issue_updated_time
        
        if latest_timestamp > LAST_CHECK_TIMESTAMP:
             LAST_CHECK_TIMESTAMP = latest_timestamp + 1
             
    else:
        print("Error fetching (Issues API):", resp.status_code, resp.text)

async def notification_loop(context):
    try:
        await fetch_and_send_notifications()
    except Exception as e:
        print("Error in notification_loop", e)

async def create_issue(update, context):
    summary = ' '.join(context.args)
    if not summary:
        await update.message.reply_text("You need to enter a title for the issue! Use: /create [title]")
        return

    data = {
        "summary": summary,
        "project": {
            "id": PROJECT_ID,
        }
    }
    headers = {"Authorization": f"Bearer {YOUTRACK_TOKEN}", "Content-Type": "application/json"}

    fields = "idReadable,summary"
    resp = requests.post(f"{YOUTRACK_URL}/api/issues?fields={fields}", headers=headers, json=data)

    if resp.status_code in [200, 201]:
        issue = resp.json()
        await update.message.reply_text(f"Issue created: *{issue.get('idReadable', '')}* - {issue.get('summary', '')}", parse_mode="Markdown")
    else:
        await update.message.reply_text(f"Error while creating issue: {resp.status_code}\n{resp.text}")

async def show_chat_id(update, context):
    chat_id = update.message.chat.id
    await update.message.reply_text(f"Your chatId is: {chat_id}")
    print(f"CHAT ID: {chat_id}")


app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("create", create_issue))
app.add_handler(CommandHandler("chatid", show_chat_id))

app.job_queue.run_repeating(notification_loop, interval=CHECK_INTERVAL, first=1)

print("NotiBoti is started...")
app.run_polling()