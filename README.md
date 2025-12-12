## ffprobe-parser

A Python command-line tool that extracts detailed metadata from audio and video files using FFprobe and regular expressions.  
If FFprobe is not available on the system, the tool automatically downloads and configures a portable local version.

**Features**

- Automatically detects or installs FFmpeg/FFprobe
- Parses metadata using regex patterns
- Supports a wide range of audio and video formats
- CLI interface with drag-and-drop file input

**Extracts:**

- Duration
- Resolution
- Framerate (FPS)
- Video codec
- Audio codec
- Audio channels
- Bitrate

**Supported Formats**

_.mp3, .wav, .flac, .aac, .m4a, .mp4, .mkv, .mov_

**Requirements**

- Python 3.7+
- Internet connection (only required if FFmpeg must be downloaded)

**Usage**

Just run the following script:

*python analizator.py*

Then enter or drag-and-drop a media file path when prompted.

**Example output**

=== Metadata for video.mp4 ===  
Duration: 00:02:13.45  
Resolution: 1920x1080  
Framerate: 29.97  
Video codec: h264  
Audio codec: aac  
Audio channels: stereo  
Bitrate: 320 kb/s  

**How It Works**

- Checks if ffprobe is available in the system PATH
- If missing, downloads a portable FFmpeg build
- Prompts the user to select a media file
- Runs ffprobe to extract raw metadata
- Uses regular expressions to parse relevant fields
- Displays the metadata in a clean, readable format
