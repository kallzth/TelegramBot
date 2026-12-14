import sys
import os
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

import logging

from flask import Flask
from threading import Thread
from telegram import Update

from telegram.ext import ApplicationBuilder, CallbackQueryHandler, CommandHandler, MessageHandler, filters, InlineQueryHandler, TypeHandler
#from telegram.ext import ApplicationBuilder, CallbackQueryHandler, CommandHandler, MessageHandler, filters, InlineQueryHandler
from bot.commands.interview import interview_handler, interview_callback_handler
from bot.utils.user_tracker import track_user_handler

from bot.core.config import TELEGRAM_BOT_TOKEN
from bot.commands.readme import readme_handler
from bot.commands.start import start_handler
from bot.commands.summarize import summarize_handler
from bot.commands.prompt import prompt_handler
from bot.commands.eng_tools import git_handler, debug_handler
from bot.commands.kb_handler import save_handler, ask_handler, clear_kb_handler
from bot.commands.image_handler import image_message_handler
from bot.commands.inline import inline_query_handler
from bot.commands.tip import tip_handler
from bot.commands.explain import explain_handler
from bot.commands.todo import todo_handler
from bot.commands.plan import plan_handler
from bot.commands.tutor import tutor_handler, tutor_image_handler
from bot.commands.exitexam import exitexam_handler, exitexam_callback_handler
from bot.commands.log_handler import log_handler, logview_handler
from bot.commands.announce import announce_handler, users_handler

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Keep-alive server
app = Flask('')

@app.route('/')
def home(): return "Bot is awake!"

def run(): app.run(host='0.0.0.0', port=8080)




async def fallback_handler(update: Update, context):
    text = update.message.text.strip()
    lower = text.lower()
    user_name = update.message.from_user.first_name
    greetings = ["hi", "hello", "hey", "hiya", "howdy", "sup", "yo"]

    if any(lower == g for g in greetings):
        await update.message.reply_text(
            f"👋 Hey {user_name}! I'm your Engineering Assistant Bot!\n\n"
            "Here's what I can do for you:\n"
            "📝 /summarize — Summarize any text\n"
            "🏗️ /prompt — Generate AI prompts\n"
            "💾 /git — Write git commit messages\n"
            "🔍 /debug — Analyze error logs\n"
            "💡 /tip — Daily engineering tip\n"
            "🧠 /explain — Explain any concept or code\n"
            "📋 /todo — Manage your task list\n"
            "🗓️ /plan — Format your daily goals\n"
            "💾 /save — Save notes to knowledge base\n"
            "❓ /ask — Ask from your knowledge base\n\n"
            "Or use the buttons below! 👇"
        )

    elif "\n" in text or update.message.reply_to_message:
        goals = [g.strip() for g in text.split("\n") if g.strip()]
        if len(goals) >= 2:
            emojis = ["🥇", "🥈", "🥉", "🎯", "⭐", "💡", "🔥", "✅"]
            formatted = f"🗓 {user_name.upper()}'S DAILY BATTLE PLAN\n"
            formatted += "━━━━━━━━━━━━━━━━━━━━\n\n"
            for i, goal in enumerate(goals):
                emoji = emojis[i] if i < len(emojis) else "✅"
                formatted += f"{emoji} {goal}\n\n"
            formatted += "━━━━━━━━━━━━━━━━━━━━\n"
            formatted += "⏰ 45 min focus → 10 min break!\n"
            formatted += f"💪 Let's crush it today, {user_name}! 🚀"
            await update.message.reply_text(formatted)
        else:
            await update.message.reply_text(
                "🤔 I didn't understand that.\n"
                "Try /start to see all available commands!"
            )
    else:
        await update.message.reply_text(
            "🤔 I didn't understand that.\n"
            "Try /start to see all available commands!"
        )


# ✅ NEW: Handle daily plan input and format it nicely
async def handle_daily_plan(context, chat_id, text):
    goals = text.strip().split("\n")
    formatted = "🗓️ YOUR DAILY PLAN\n"
    formatted += "━━━━━━━━━━━━━━━━━━\n\n"
    for i, goal in enumerate(goals, 1):
        formatted += f"🎯 Task {i}: {goal.strip()}\n"
    formatted += "\n━━━━━━━━━━━━━━━━━━\n"
    formatted += "💡 Tip: Focus on one task at a time!\n"
    formatted += "⏰ Remember to take breaks every 45 mins!\n"
    formatted += "🔥 Let's crush it today, Engineer! 💻"
    await context.bot.send_message(chat_id=chat_id, text=formatted)

# ✅ NEW: Fallback handler for plain messages like "hi"
async def fallback_handler(update: Update, context):
    text = update.message.text.strip()
    lower = text.lower()
    greetings = ["hi", "hello", "hey", "hiya", "howdy", "sup", "yo"]
    time_greetings = ["good morning", "morning", "gm", "good afternoon", "good evening", "good night"]

    if any(lower == g for g in greetings):
        await update.message.reply_text(
            "👋 Hey! I'm your Engineering Assistant Bot!\n\n"
            "Here's what I can do for you:\n"
            "📝 /summarize — Summarize any text\n"
            "🏗️ /prompt — Generate AI prompts\n"
            "💾 /git — Write git commit messages\n"
            "🔍 /debug — Analyze error logs\n"
            "💡 /tip — Daily engineering tip\n"
            "🧠 /explain — Explain any concept or code\n"
            "📋 /todo — Manage your task list\n"
            "🗓️ /plan — Format your daily goals\n"
            "💾 /save — Save notes to knowledge base\n"
            "❓ /ask — Ask from your knowledge base\n\n"
            "Or use the buttons below! 👇"
        )



    elif any(lower.startswith(g) for g in time_greetings):
        user_name = update.message.from_user.first_name  # ← ADD THIS
        hour = update.message.date.hour  # UTC hour
        if hour < 12:
            reply = f"☀️ Good morning, {user_name}! Ready to build something great today? 💻🚀"
        elif hour < 17:
            reply = f"🌤️ Good afternoon, {user_name}! Keep grinding! 💪"
        else:
            reply = f"🌙 Good evening, {user_name}! Hope you crushed it today! 🔥"
        await update.message.reply_text(reply)


    # ✅ Detect daily plan — multi-line or reply to morning reminder
    elif "\n" in text or update.message.reply_to_message:
        goals = [g.strip() for g in text.split("\n") if g.strip()]
        
        if len(goals) >= 2:  # Only format if 2+ lines
            emojis = ["🥇", "🥈", "🥉", "🎯", "⭐", "💡", "🔥", "✅"]
            formatted = "🗓 YOUR DAILY BATTLE PLAN\n"
            formatted += "━━━━━━━━━━━━━━━━━━━━\n\n"
            for i, goal in enumerate(goals):
                emoji = emojis[i] if i < len(emojis) else "✅"
                formatted += f"{emoji} {goal}\n\n"
            formatted += "━━━━━━━━━━━━━━━━━━━━\n"
            formatted += "⏰ 45 min focus → 10 min break!\n"
            formatted += "💪 Let's crush it today! 🚀"
            await update.message.reply_text(formatted)
        else:
            await update.message.reply_text(
                "🤔 I didn't understand that.\n"
                "Try /start to see all available commands!\n\n"
                "💡 Tip: To format your daily plan, type each goal on a new line!"
            )
    else:
        await update.message.reply_text(
            "🤔 I didn't understand that.\n"
            "Try /start to see all available commands!\n\n"
            "💡 Tip: To format your daily plan, type each goal on a new line!"
        )



if __name__ == '__main__':
    Thread(target=run, daemon=True).start()
    print("🌍 Keep-alive server started on port 8080...")

    application = ( 
        ApplicationBuilder()
        .token(TELEGRAM_BOT_TOKEN)
        .connect_timeout(30)
        .read_timeout(30)
        .write_timeout(30)
        .pool_timeout(30)
        .get_updates_connect_timeout(30)
        .get_updates_read_timeout(30)
        .build()
 )
    job_queue = application.job_queue

   
    # Register all handlers
    application.add_handler(TypeHandler(Update, track_user_handler), group=-1)
    application.add_handler(CommandHandler('start', start_handler))
    application.add_handler(CommandHandler('summarize', summarize_handler))
    application.add_handler(CommandHandler('prompt', prompt_handler))
    application.add_handler(CommandHandler('git', git_handler))
    application.add_handler(CommandHandler('debug', debug_handler))
    application.add_handler(InlineQueryHandler(inline_query_handler))
    application.add_handler(CommandHandler('save', save_handler))
    application.add_handler(CommandHandler('ask', ask_handler))
    application.add_handler(CommandHandler('clear_kb', clear_kb_handler))
    application.add_handler(CommandHandler('plan', plan_handler))
    application.add_handler(CommandHandler('tip', tip_handler))
    application.add_handler(CommandHandler('explain', explain_handler))
    application.add_handler(CommandHandler('exitexam', exitexam_handler))
    application.add_handler(CommandHandler('todo', todo_handler))
    application.add_handler(CommandHandler('readme', readme_handler))
    application.add_handler(CommandHandler('log', log_handler))
    application.add_handler(CommandHandler('tutor', tutor_handler))
    application.add_handler(CommandHandler('logview', logview_handler))
    application.add_handler(MessageHandler(filters.PHOTO, image_message_handler))
    application.add_handler(CommandHandler('interview', interview_handler))
    application.add_handler(CommandHandler('announce', announce_handler))
    application.add_handler(CommandHandler('users', users_handler))
    application.add_handler(CallbackQueryHandler(interview_callback_handler, pattern="^interview_"))
    application.add_handler(MessageHandler(filters.Text("📝 Summarize"), summarize_handler))
    application.add_handler(MessageHandler(filters.Text("🏗️ Prompt Gen"), prompt_handler))
    application.add_handler(MessageHandler(filters.Text("💾 Git Commit"), git_handler))
    application.add_handler(MessageHandler(filters.Text("🔍 Debug Log"), debug_handler))
    application.add_handler(MessageHandler(filters.Text("💡 Daily Tip"), tip_handler))
    application.add_handler(MessageHandler(filters.Text("📋 Todo List"), todo_handler))
    application.add_handler(MessageHandler(filters.Text("📚 Tutor"), tutor_handler))
    application.add_handler(MessageHandler(filters.Text("🗓️ Plan Your Day"), plan_handler))
    application.add_handler(MessageHandler(filters.Text("📄 README Gen"), readme_handler))
    application.add_handler(MessageHandler(filters.Text("🎤 Interview"), interview_handler))
    application.add_handler(MessageHandler(filters.Text("🎓 Exit Exam"), exitexam_handler))
    application.add_handler(CallbackQueryHandler(exitexam_callback_handler, pattern="^exitexam_"))
    application.add_handler(CallbackQueryHandler(exitexam_callback_handler, pattern="^explain_"))
    
    
    


    # ✅ NEW: Fallback for plain messages (hi, hello, unknown text)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback_handler))

    async def set_commands(app):
     await app.bot.set_my_commands([
        ("start",     "🏠 Start the bot"),
        ("summarize", "📝 Summarize any text"),
        ("prompt",    "🏗️ Generate AI prompts"),
        ("git",       "💾 Generate git commit message"),
        ("debug",     "🔍 Analyze error logs"),
        ("explain",   "🧠 Explain any concept or code"),
        ("tip",       "💡 Get a daily engineering tip"),
        ("todo",      "📋 Manage your task list"),
        ("plan",      "🗓️ Format your daily goals"),
        ("readme",    "📄 Generate a README.md file"),
        ("interview", "🎤 Get a mock interview question"),
        ("exitexam",  "🎓 Practice exit exam questions"),
        ("tutor",     "📚 Pearson Curriculum AI Tutor (Years 1-9)"),
        ("save",      "💾 Save notes to knowledge base"),
        ("ask",       "❓ Ask from your knowledge base"),
        ("clear_kb",  "🗑️ Clear your knowledge base"),
        ("log",       "📊 Log anything to Google Sheets"),
        ("logview",   "📋 View your recent logs"),
        # set_my_commands for admin-only commands
        ("announce", "📢 Send announcement to all users (admin only)"),
        ("users",    "👥 View user stats (admin only)"),
    ])

    application.post_init = set_commands

  
    print("🤖 Bot is running with all fixes applied!")

    async def error_handler(update, context):
       logging.error("Bot error: %s", context.error)

    application.add_error_handler(error_handler)

    application.run_polling(bootstrap_retries=-1)
