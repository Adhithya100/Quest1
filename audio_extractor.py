import yt_dlp
import imageio_ffmpeg
import os
import time

def extract_audio(url: str, output_filename: str = "temp/audio") -> str:
    """
    Downloads only the audio track from the given URL using yt-dlp and FFmpeg.
    Returns the exact path to the downloaded audio file (converted to .wav).
    """
    start_time = time.time()

    # Create the temp directory if it doesn't exist
    os.makedirs(os.path.dirname(output_filename), exist_ok=True)

    # 1. Dynamically locate the portable FFmpeg binary we installed via pip
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    
    # 2. Configure yt-dlp to use our portable FFmpeg and convert cleanly to .wav
    ydl_opts = {
        # Strategy: 
        # 1. 'bestaudio': Try to grab audio-only (Works perfectly on YouTube, extremely fast)
        # 2. 'best[height<=360]': If audio-only doesn't exist (OK.ru), grab a small 360p video to ensure fast download (avoids 1.47GB file)
        # 3. 'worst': Fallback if everything else fails.
        'format': 'bestaudio/best[height<=360]/worst',
        'outtmpl': output_filename + '.%(ext)s', 
        'ffmpeg_location': ffmpeg_path,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
        }],
        'quiet': False, # Allow terminal output for debugging
        'nocheckcertificate': True, # Bypass strict SSL validation for sites like ok.ru
        'legacyserverconnect': True, # Fix for Python 3.12+ OpenSSL bugs
        'extractor_retries': 10, # Force aggressive retries if the server randomly drops the connection
        'file_access_retries': 10,
        'fragment_retries': 10,
        'concurrent_fragment_downloads': 10 # Download 10 fragments in parallel to bypass throttling!
    }

    print(f"Downloading audio stream from {url}...")
    
    info = None
    # We use a manual brute-force python loop to guarantee it keeps trying if OK.ru drops the connection on the first page load
    for attempt in range(5):
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                break
        except Exception as e:
            print(f"yt-dlp connection dropped by server. Retrying (Attempt {attempt + 1}/5)...")
            time.sleep(2)
            
    if not info:
        print("FAILED: Could not establish a stable connection to download audio.")
        return ""
        
    # Determine the raw downloaded filename (e.g. temp_audio.webm)
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        downloaded_file_path = ydl.prepare_filename(info)
        
        # Because we post-process to wav, yt-dlp changes the extension automatically.
        # We calculate the final expected filename here.
        final_path = os.path.splitext(downloaded_file_path)[0] + '.wav'
        
    elapsed_time = time.time() - start_time
    print(f"Audio isolated and saved to: {final_path}")
    print(f"Extraction Pipeline Time: {elapsed_time:.2f} seconds")
    return final_path

# Quick test block to ensure it works independently
if __name__ == "__main__":
    test_url = "https://ok.ru/video/248244667877"
    extract_audio(test_url)
