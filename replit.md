# The Queen Bot - Discord Voice Channel Bot

## Overview

The Queen Bot is a Python-based Discord automation tool designed to maintain a 24/7 presence in Discord voice channels. It features "The Queen," a girl chatbot persona that responds in Banglish (Bengali + English mix) and is powered by OpenAI's GPT-5-nano (latest reasoning model released August 2025). The bot supports customizable status modes, includes a Flask-based keep-alive server for deployment, and integrates advanced AI for intelligent, context-aware conversations. Its core purpose is to automate Discord account presence while providing an engaging, memory-enabled chatbot experience with a human-like persona.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Structure
- **Single-file architecture**: `main.py` is the primary entry point.
- **WebSocket-based communication**: Utilizes Discord's WebSocket API for real-time voice channel connectivity.
- **Environment-based configuration**: Sensitive credentials and configuration are stored in environment variables.

### Core Components

**1. Voice Channel Connection & Admin Commands**
- Persistent WebSocket connection to Discord voice channels, supporting both regular and stage channels.
- Configurable self-mute/self-deaf options and status mode selection.
- Admin-only commands (`!join`, `!leave`, `!mute`, `!unmute`, `!scan`, `!spam`) for voice control, server scanning, and bulk messaging with server rule validation.
- Dynamic voice state updates and multi-guild support.

**2. Keep-Alive System**
- Flask web server (`keep_alive.py`) runs on port 5000, providing an HTTP endpoint for external uptime monitors.
- Threaded execution prevents blocking of the main application logic.

**3. AI Chat Integration - "Nila Rahman" (The Queen)**
- OpenAI GPT-5-nano integration with a highly authentic "Nila" persona based on Bangladeshi Gen Z communication patterns.
- **Character Profile**: Nila Rahman, 19, a BBA student from Uttara, Dhaka, with specific hobbies, family background, and cultural traits.
- **Authentic Bangladeshi Gen Z Personality**: Confident yet shy, warm, socially conscious, creative, resilient, and prone to overthinking.
- **Communication Style**: Natural Banglish code-switching, Gen Z texting rules (mostly lowercase, minimal punctuation, short messages, strategic emojis), and authentic phrases.
- **Cultural Integration**: References to Bangladeshi weather, traffic, food, daily struggles, and cultural events.
- **Time-Aware Contextual Responses**: Dynamic responses based on current time of day (morning, afternoon, evening, night) and special days like Friday, adapted for Bangladesh Standard Time (UTC+6).
- **Advanced Daily Routine Knowledge**: Simulates Nila's daily activities.
- **Professional Human Simulation**:
    - **Typing Delay System**: Realistic typing speed (15 chars/second average) with random delays.
    - **Discord Typing Indicator**: Shows "typing..." before messages.
    - **Message Replies**: Always replies to the original message.
- **Memory System**:
    - **Perfect Recall**: Remembers user names, preferences, and past conversations.
    - **Relationship Progression**: Simulates evolving relationships from stranger to friend.
    - **Context Awareness**: Tracks life events and interests.
    - **100 Message History**: Maintains the last 100 messages per user for deep context.
- **Emotional Intelligence**: Detects and responds appropriately to user emotions.
- **CRITICAL Identity Protection**: NEVER admits to being an AI; maintains human identity under all circumstances.
- **Response Strategy**: A 7-step process for natural, empathetic, and context-aware replies.
- **Technical Implementation**: JSON-based conversation persistence, per-user context, dynamic system prompt, human typing simulation, and a 100-message rolling context window.
- **Response Triggers**: Direct mentions, reply detection, "the queen" (legacy), "nila" (primary), and `!ai` command prefix.
- **Quality Assurance**: Responses are designed to be indistinguishable from a real 19-year-old Bangladeshi girl, with cultural and linguistic accuracy.

**4. Message Routing & Reply Detection**
- Supports regular and secret messages, with environment-based channel routing.
- Advanced reply detection using embedded `referenced_message` from Discord events and a REST API fallback.

### Design Patterns

- **Threading Model**: Flask server runs in a separate thread.
- **Configuration Management**: Environment variables for all parameters (e.g., `TOKEN`, `GUILD_ID`, `OPENAI_API_KEY`).
- **Data Persistence & Database System**:
    - **SQLite Database (`discord_bot.db`)**: Primary storage for `servers`, `channels`, `server_rules`, `users`, and `conversation_history` tables, replacing JSON-only storage for scalability.
    - **Database Features**: Thread-safe connections, automatic indexing, guild-aware history, conversation cleanup, and migration from legacy JSON.
    - **Server Rules System**: Automatically detects and extracts rules from Discord channels (e.g., #rules), stores them, and includes them in AI context for compliance.
    - **Server Explorer (`discord_explorer.py`)**: Scans and indexes server channels and rules.
    - **Conversation History**: Full history stored in the database with guild and channel context, with `conversation_memory.json` as a legacy backup.
- **Authentication & Security**: Token-based authentication, HTTPS headers, admin-only command restrictions.

## External Dependencies

### Third-Party Services
1.  **Discord API**: WebSocket for voice, REST API for messages, user token authentication.
2.  **OpenAI API**: GPT-5-nano model (latest reasoning model, Aug 2025) for conversational AI, API key authentication.
3.  **Uptime Monitoring Service**: Expected to ping the Flask endpoint (external to this project).

### Python Libraries
-   `requests`: HTTP client.
-   `websocket-client`: WebSocket connectivity.
-   `Flask`: Web server.
-   `openai`: OpenAI Python SDK.
-   Standard library: `os`, `sys`, `json`, `time`, `threading`, `collections`.

### Data Storage
-   **SQLite Database**: `discord_bot.db` for all persistent data.
-   **File-based**: `conversation_memory.json` (legacy backup).
-   **In-memory**: `defaultdict` for runtime conversation state.

### Deployment Platform
-   **Replit**: Primary target platform.
-   **Python 3.x**: Required runtime.
-   **Network**: Outbound connections to Discord and OpenAI APIs.

## Replit Setup Instructions

### Required Environment Variables (Secrets)

To run this bot on Replit, you need to configure the following environment variables in the Secrets tab:

1. **TOKEN** (Required) - Your Discord user token(s)
   - **Single Account**: Just paste your token
   - **Multiple Accounts (NEW!)**: Separate tokens with commas
   - Example: `token1,token2,token3`
   - All accounts will join the same voice channel and respond to commands
   - How to get: See the Discord Token Guide below
   
2. **GUILD_ID** (Required) - Your Discord server ID
   - Right-click on your server icon → Copy Server ID
   
3. **CHANNEL_ID** (Required) - The voice channel ID to join
   - Right-click on the voice channel → Copy Channel ID
   - All bot accounts will join this channel
   
4. **ADMIN_USER_ID** (Optional) - Your Discord user ID for admin commands
   - Settings → Advanced → Enable Developer Mode
   - Right-click on your username → Copy User ID
   - For multiple admins, separate IDs with commas: `123456,789012,345678`
   
5. **SECRET_CHANNEL_ID** (Optional) - Channel for secret messages
   - Right-click on the channel → Copy Channel ID
   
6. **OPENAI_API_KEY** (Optional) - For AI chatbot feature
   - Get from: https://platform.openai.com/api-keys

### How to Get Your Discord Token

**⚠️ WARNING**: Never share your Discord token with anyone. It gives full access to your account.

1. Open Discord in your web browser (not the app)
2. Press F12 to open Developer Tools
3. Go to the "Network" tab
4. Click on any Discord channel
5. Look for requests starting with "messages"
6. Click on one and find the "Headers" section
7. Scroll to "Request Headers" and find "authorization"
8. Copy the value - this is your token

### Running the Bot

1. Add all required secrets in the Secrets tab (lock icon on the left)
2. Click the "Run" button at the top
3. The bot will:
   - Validate all tokens
   - Connect each account to the Discord voice channel
   - Start the Flask server on port 5000 (for uptime monitoring)
   - Listen for messages on all accounts if OPENAI_API_KEY is set
   - Show "🚀 Starting X Discord Bot Instances..." where X is the number of tokens

### Multi-Account Setup (Advanced)

To run multiple Discord accounts simultaneously:

1. Get Discord tokens for each account (see Discord Token Guide)
2. In Replit Secrets, set TOKEN to comma-separated tokens:
   ```
   token1,token2,token3
   ```
3. Run the bot - you'll see:
   ```
   🤖 Found 3 Discord Token(s)
   [BOT 1] ✅ Logged in as account1
   [BOT 2] ✅ Logged in as account2  
   [BOT 3] ✅ Logged in as account3
   ```
4. All accounts will:
   - Join the same voice channel
   - Respond to admin commands
   - Stay online 24/7

**Benefits:**
- Multiple accounts = Better presence
- All accounts respond to the same commands
- Share the same AI chatbot personality
- Synchronized voice channel presence

### Keep the Bot Online 24/7

To keep your bot running 24/7, use an uptime monitoring service:

1. Copy your Replit URL (shown in the webview)
2. Sign up for a free uptime monitor:
   - UptimeRobot: https://uptimerobot.com
   - Cron-job.org: https://cron-job.org
3. Add your Replit URL to ping every 5 minutes
4. This prevents Replit from sleeping your app

### Features

- **Voice Channel Presence**: Stays connected 24/7 to the configured voice channel
- **AI Chatbot** (if OPENAI_API_KEY is set): "Nila" - a Bangladeshi Gen Z persona
- **Admin Commands** (if ADMIN_USER_ID is set):
  - `!join <channel_id>` - Join a different voice channel
  - `!leave` - Leave the current voice channel
  - `!mute` / `!unmute` - Toggle self-mute
  - `!scan` - Scan server for channels and rules
  - `!spam <count> <message>` - Send bulk messages (respects server rules)
- **Memory System**: Remembers conversations and user preferences
- **Server Rules Awareness**: Automatically learns and respects server rules

### Recent Changes (Replit Environment Setup - November 2024)

- ✅ Installed all Python dependencies (python-dotenv, websocket-client, Flask, OpenAI, etc.)
- ✅ Configured workflow to run `python main.py` with webview on port 5000
- ✅ Created `.env.example` template for environment variables
- ✅ Added comprehensive `.gitignore` for Python projects
- ✅ **NEW: Multi-token support** - Run multiple Discord accounts simultaneously
  - Each account gets its own WebSocket connection
  - All accounts join the same voice channel
  - All accounts respond to admin commands
  - Simple comma-separated token configuration
- ✅ Ready to run once Discord token(s) and IDs are configured in Replit Secrets