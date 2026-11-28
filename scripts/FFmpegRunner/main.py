import json
import subprocess
import shutil
import os

with open("/app/vars.json") as f:
    vars = json.load(f)

output_file_name = vars["output_file_name"]
runs_output_file_path = os.path.join("/app/output/run", output_file_name)
args = vars["args"]

command = ["ffmpeg", *args, runs_output_file_path]

print("$ " + " ".join(command))
p = subprocess.Popen(command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        cwd="/app/workspace")
    
log = p.stdout.read().decode("UTF-8")
p.wait()

print(log)

with open("/app/output/output.json", "w") as f:
    json.dump({
        "webhook": {
            "title": f"FFmpeg {output_file_name}",
            "embeds": [
                {
                    "fields": [
                        
                    ],
                }
            ],
            "include_file": {
                "name": output_file_name,
                "path": f"run/{output_file_name}"
            }
        }
    }, f)