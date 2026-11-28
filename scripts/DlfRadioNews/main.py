import requests
import json
from datetime import datetime
from zoneinfo import ZoneInfo

NEWS_BROADCAST_ID = 169

EXPECTED_TIME = datetime.today().replace(hour=6, minute=0, tzinfo=ZoneInfo("Europe/Berlin"))
EXPECTED_UNIX = int(EXPECTED_TIME.timestamp())

print(f"broadcast_time={EXPECTED_TIME}")
print(f"broadcast_unix={EXPECTED_UNIX}")

def get_news_audio_url():
    def difference_to_full_broadcast(broadcast):
        broadcast_unix = int(broadcast["audio_time"])
        return abs(broadcast_unix - EXPECTED_UNIX)
    
    r = requests.get(f"https://dlf-audiothek-appapi.deutschlandradio.de/v2/audios-by-broadcast?broadcast_id={NEWS_BROADCAST_ID}")
    data = r.json()

    broadcasts = data["audio_list"]
    broadcasts.sort(key=difference_to_full_broadcast)

    broadcast = broadcasts[0]
    print("title="+broadcast["audio_title"])
    print("length_secs="+broadcast["audio_duration"])
    
    audio_url = broadcast["audio_path_abs"]
    print("url="+audio_url)

    return audio_url

audio_url = get_news_audio_url()

with open("/app/output/run/audio.mp3", "wb") as f:
    r = requests.get(audio_url)
    f.write(r.content)

formatted_date = datetime.strftime(EXPECTED_TIME, "%Y%m%d")
ffmpeg_output_file_name = f"{formatted_date}dlfnews.mp3"

vars = {
    "args": [
        "-i", "audio.mp3",
        "-af", "atrim=start=4,asetpts=PTS-STARTPTS,areverse,asetpts=PTS-STARTPTS,atrim=start=8.5,asetpts=PTS-STARTPTS,areverse",
        "-c:a", "libmp3lame",
        "-b:a", "64k",
        "-ac", "1"
    ],
    "output_file_name": ffmpeg_output_file_name
}

with open("/app/output/output.json", "w") as f:
    json.dump({
        "new_tasks": [
            {
                "script": "FFmpegRunner",
                "data": {
                    "input_files": [{
                        "server": {
                            "folder": "run",
                            "run_id": "parent",
                            "path": "audio.mp3"
                        },
                        "client": "audio.mp3"
                    }],
                    "vars": vars
                }
            }
        ]
    }, f)