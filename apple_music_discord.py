#!/usr/bin/env python3
import subprocess
import time
import json
import urllib.request
import urllib.parse
import sys
from pypresence import Presence, exceptions as rpc_exceptions

CLIENT_ID = "1521664915008651497"
POLL_INTERVAL = 5
ARTWORK_CACHE = {}


def get_music_info():
    script = '''
    tell application "System Events"
        if not (exists process "Music") then return "NOT_RUNNING"
    end tell
    tell application "Music"
        if player state is not playing then return "NOT_PLAYING"
        set trackName to name of current track
        set trackArtist to artist of current track
        set trackAlbum to album of current track
        set trackDuration to duration of current track
        set playerPos to player position
        return trackName & "|||" & trackArtist & "|||" & trackAlbum & "|||" & (trackDuration as string) & "|||" & (playerPos as string)
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=5,
        )
        output = result.stdout.strip()
        if output in ("NOT_RUNNING", "NOT_PLAYING", ""):
            return None
        parts = output.split("|||")
        if len(parts) != 5:
            return None
        return {
            "title": parts[0],
            "artist": parts[1],
            "album": parts[2],
            "duration": float(parts[3]),
            "position": float(parts[4]),
        }
    except (subprocess.TimeoutExpired, Exception):
        return None


def get_artwork_url(title, artist, album):
    cache_key = f"{title}:{artist}:{album}"
    if cache_key in ARTWORK_CACHE:
        return ARTWORK_CACHE[cache_key]

    query = f"{title} {artist} {album}"
    params = urllib.parse.urlencode({
        "term": query,
        "media": "music",
        "limit": "1",
    })
    url = f"https://itunes.apple.com/search?{params}"

    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read())
        if data.get("resultCount", 0) > 0:
            artwork = data["results"][0].get("artworkUrl100", "")
            artwork = artwork.replace("100x100", "600x600")
            ARTWORK_CACHE[cache_key] = artwork
            return artwork
    except Exception:
        pass

    ARTWORK_CACHE[cache_key] = None
    return None


def main():
    print("Apple Music Discord Rich Presence")
    print("Discordに接続中...")

    rpc = Presence(CLIENT_ID)
    connected = False

    while not connected:
        try:
            rpc.connect()
            connected = True
            print("Discord接続完了!")
        except Exception:
            print("Discordが見つかりません。5秒後にリトライ...")
            time.sleep(5)

    print(f"{POLL_INTERVAL}秒ごとにApple Musicを監視中... (Ctrl+Cで終了)")
    last_track_key = None
    session_start = None

    try:
        while True:
            info = get_music_info()
            if info is None:
                if last_track_key is not None:
                    rpc.clear()
                    last_track_key = None
                    session_start = None
                    print("再生停止 - ステータスをクリア")
                time.sleep(POLL_INTERVAL)
                continue

            track_key = f"{info['title']}:{info['artist']}"
            artwork_url = get_artwork_url(info["title"], info["artist"], info["album"])

            if session_start is None:
                session_start = int(time.time() - info["position"])

            rpc.update(
                details=info["title"],
                state=info["artist"],
                large_image=artwork_url or "apple_music",
                large_text=info["album"],
                start=session_start,
            )

            if track_key != last_track_key:
                print(f"♪ {info['title']} - {info['artist']}")
                last_track_key = track_key

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n終了中...")
        rpc.clear()
        rpc.close()
        print("終了しました")


if __name__ == "__main__":
    main()
