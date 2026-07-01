# Apple Music Discord Rich Presence

Display your Apple Music playback status on Discord, similar to Spotify's integration.

![macOS](https://img.shields.io/badge/platform-macOS-lightgrey)
![Python](https://img.shields.io/badge/python-3.9+-blue)

## Features

- Shows currently playing track name and artist on your Discord profile
- Displays album artwork (fetched automatically from iTunes API)
- Shows elapsed listening time
- Lightweight (~20-30MB memory, near-zero CPU usage)

## Setup

### 1. Create a Discord Application

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click **New Application** and name it `Apple Music` (this name appears as "Playing **Apple Music**" on your profile)
3. Copy the **Application ID**

### 2. Install and run

```bash
git clone https://github.com/YOUR_USERNAME/apple-music-discord.git
cd apple-music-discord
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Edit `CLIENT_ID` in `apple_music_discord.py` with your Application ID, then:

```bash
python3 apple_music_discord.py
```

### 3. Discord settings

Make sure **Settings → Activity Privacy → Display current activity as a status message** is enabled.

## Requirements

- macOS (uses Apple Music via AppleScript)
- Python 3.9+
- Discord desktop app running
