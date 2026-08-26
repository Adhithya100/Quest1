import subprocess
import yt_dlp
import imageio_ffmpeg
import os
import time

def extract_frame(video_url: str, timestamp_sec: float, output_image_path: str = "temp/target_frame.jpg") -> str:
    """
    Extracts a single frame directly from the internet stream at the exact timestamp.
    No video downloading required!
    """
    start_time = time.time()
    print(f"Fetching optimal video stream URL from: {video_url}")
    
    # We want the best video-only or video+audio stream (avoiding massive 4K streams since it's just a frame)
    ydl_opts = {
        'format': 'bestvideo[height<=720]/best[height<=720]/best',
        'quiet': True,
        'nocheckcertificate': True,
        'legacyserverconnect': True,
        'extractor_retries': 10, # Crucial: Retry if OK.ru randomly drops the connection
        'file_access_retries': 10,
        'fragment_retries': 10
    }
    
    info = None
    # yt-dlp's internal retries sometimes give up immediately on ConnectionResetErrors.
    # We use a manual brute-force python loop to guarantee it keeps trying.
    for attempt in range(5):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=False)
                break
        except Exception as e:
            print(f"yt-dlp connection dropped by server. Retrying (Attempt {attempt + 1}/5)...")
            time.sleep(2)
            
    if not info:
        print("FAILED: Could not establish a stable connection to extract URL.")
        return ""
        
    stream_url = info.get('url')
    http_headers = info.get('http_headers', {})
    actual_fps = info.get('fps', 25.0) # Fallback to 25 if OK.ru manifest hides it
    
    if not stream_url:
            print("FAILED: Could not extract raw stream URL.")
            return ""

    print(f"Stream found! Connecting via FFmpeg to jump to {timestamp_sec:.2f}s...")
    
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    
    os.makedirs(os.path.dirname(output_image_path), exist_ok=True)
    
    # Format the HTTP headers for FFmpeg
    headers_str = "".join([f"{k}: {v}\r\n" for k, v in http_headers.items()])
    
    # Delete the old image if it exists so we don't accidentally return it on failure
    if os.path.exists(output_image_path):
        os.remove(output_image_path)
    
    # Fast-seek (-ss) before the input (-i) means FFmpeg seeks over the network without downloading everything before it
    command = [
        ffmpeg_path,
        "-y" # Overwrite output if it exists
    ]
    
    # Pass the yt-dlp headers into FFmpeg so OK.ru doesn't reject us as a bot!
    if headers_str:
        command.extend(["-headers", headers_str])
        
    command.extend([
        "-ss", str(timestamp_sec), # Fast seek to exactly the timestamp
        "-i", stream_url, # Input directly from network stream
        "-frames:v", "1", # Extract exactly 1 frame
        "-q:v", "2", # High quality JPEG compression
        output_image_path
    ])
    
    try:
        # Run ffmpeg in the background
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        if result.returncode == 0 and os.path.exists(output_image_path):
            elapsed = time.time() - start_time
            print(f"SUCCESS: Frame captured directly from the network in {elapsed:.2f} seconds.")
            print(f"Saved to: {os.path.abspath(output_image_path)}")
            return os.path.abspath(output_image_path), actual_fps
        else:
            print("FAILED: FFmpeg did not output the image.")
            print("FFmpeg Error:\n", result.stderr)
            return "", 0.0
    except Exception as e:
        print(f"FAILED: FFmpeg crash - {str(e)}")
        return "", 0.0

if __name__ == "__main__":
    test_url = "https://ok.ru/video/248244667877"
    target_time = 2729.62 # 45 minutes and 29 seconds (the exact moment we found!)
    extract_frame(test_url, target_time)
