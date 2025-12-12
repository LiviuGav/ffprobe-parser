import os
import subprocess
import re
import sys
import urllib.request
import zipfile

FFMPEG_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
FFMPEG_FOLDER = "ffmpeg"
FFMPEG_CHECKSUM_FILE = os.path.join(FFMPEG_FOLDER, ".ffmpeg_ok")

MEDIA_EXTENSIONS = (".mp3", ".wav", ".flac", ".aac", ".m4a", ".mp4", ".mkv", ".mov")

def show_download_progress(block_num, block_size, total_size):
    if total_size == -1:
        print(f"Descărcat: {block_num * block_size} bytes", end='\r')
    else:
        downloaded = block_num * block_size
        if downloaded >= total_size:
            downloaded = total_size
        percent = (downloaded / total_size) * 100
        bar_length = 40
        filled = int(bar_length * downloaded // total_size)
        bar = '#' * filled + '-' * (bar_length - filled)
        print(f"Progres: [{bar}] {percent:.1f}% ({downloaded / (1024**2):.1f} MB / {total_size / (1024**2):.1f} MB)", end='\r')

def get_ffmpeg_path():
    for root, dirs, files in os.walk(FFMPEG_FOLDER):
        if "ffmpeg.exe" in files:
            return os.path.join(root, "ffmpeg.exe")
        if "ffmpeg" in files and os.name != "nt":
            return os.path.join(root, "ffmpeg")
    return None

def is_ffmpeg_valid():
    return os.path.exists(FFMPEG_CHECKSUM_FILE) and get_ffmpeg_path() is not None

def is_ffmpeg_installed():
    try:
        subprocess.run(["ffprobe", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except FileNotFoundError:
        return False

def download_ffmpeg():
    os.makedirs(FFMPEG_FOLDER, exist_ok=True)
    zip_path = "ffmpeg.zip"
    try:
        print("Se descarcă ffmpeg...")
        urllib.request.urlretrieve(FFMPEG_URL, zip_path, show_download_progress)
        print("\nDezarhivare...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(FFMPEG_FOLDER)
        os.remove(zip_path)
        with open(FFMPEG_CHECKSUM_FILE, 'w') as f:
            f.write("ffmpeg verificat")
        print(f"ffmpeg a fost instalat în {FFMPEG_FOLDER}")
        return True
    except Exception as e:
        print(f"Eroare la descărcare ffmpeg: {e}")
        return False

def setup_ffmpeg_env():
    ffmpeg_path = get_ffmpeg_path()
    if ffmpeg_path:
        os.environ["FFMPEG_PATH"] = ffmpeg_path
        ffmpeg_dir = os.path.dirname(ffmpeg_path)
        os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
        print(f"ffmpeg/ffprobe disponibil la: {ffmpeg_path}")
    else:
        print("Eroare: ffmpeg/ffprobe nu a putut fi configurat")
        sys.exit(1)

def run_ffprobe(file):
    try:
        result = subprocess.run(
            ["ffprobe", "-hide_banner", "-i", file],
            stderr=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True
        )
        return result.stderr
    except FileNotFoundError:
        print("ffprobe nu este disponibil")
        sys.exit(1)

def extract(regex, text):
    match = re.search(regex, text)
    return match.group(1) if match else "N/A"

def select_file_cli():
    print("Introduceți calea completă a fișierului media sau trageți-l aici și apăsați Enter:")
    file = input().strip()

    if file.startswith("& "):
        file = file[2:].strip()

    file = file.strip("'\"")

    file = os.path.normpath(os.path.abspath(file))

    if not os.path.exists(file):
        print(f"Fișierul nu există! ({file})")
        sys.exit(1)
    if not file.lower().endswith(MEDIA_EXTENSIONS):
        print("Fișierul nu este un format media suportat!")
        sys.exit(1)

    return file

file = select_file_cli()

if is_ffmpeg_installed():
    print("ffprobe a fost găsit în PATH-ul sistemului")
elif is_ffmpeg_valid():
    print("ffmpeg/ffprobe găsit local și valid")
    setup_ffmpeg_env()
else:
    print("ffmpeg/ffprobe nu a fost găsit. Se descarcă...")
    if not download_ffmpeg():
        print("Eroare: nu s-a putut descărca ffmpeg")
        sys.exit(1)
    setup_ffmpeg_env()

data = run_ffprobe(file)

video_codecs = re.findall(r"Stream #\d+:\d+.*Video:\s([^\s,]+)", data)
audio_codecs = re.findall(r"Stream #\d+:\d+.*Audio:\s([^\s,]+)", data)

codec_video = video_codecs[0] if video_codecs else "N/A"
codec_audio = audio_codecs[0] if audio_codecs else "N/A"

fps_match = re.search(r"(\d+(?:\.\d+)?)\sfps", data)
framerate = fps_match.group(1) if fps_match else "N/A"

duration = extract(r"Duration:\s(\d{2}:\d{2}:\d{2}\.\d{2})", data)
resolution = extract(r"(\d{3,4}x\d{3,4})", data)

channels_match = re.search(r"Audio:.*?,\s*(mono|stereo|\d+\s?channel[s]?)", data, re.IGNORECASE)
channels = channels_match.group(1) if channels_match else "N/A"

bitrate = extract(r"bitrate:\s(\d+)\skb\/s", data)

print(f"\n=== Metadata pentru {file} ===")
print("Durata:", duration)
print("Rezoluție:", resolution)
print("Framerate:", framerate)
print("Codec video:", codec_video)
print("Codec audio:", codec_audio)
print("Canale audio:", channels)
print("Bitrate:", bitrate)
