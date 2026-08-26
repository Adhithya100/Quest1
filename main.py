import argparse
import sys
import time
from audio_extractor import extract_audio
from transcriber import find_phrase_timestamp
from frame_extractor import extract_frame

def run_pipeline(video_url: str, target_phrase: str, threshold: int = 85) -> dict:
    total_start = time.time()
    print("=" * 70)
    print("PIPELINE START: AUDIO-FIRST SEARCH")
    print(f"Target Video: {video_url}")
    print(f"Target Phrase: '{target_phrase}'")
    print("=" * 70)
    
    # Step 1: Extract Audio
    print("\n--- STEP 1: AUDIO EXTRACTION ---")
    audio_path = extract_audio(video_url)
    
    if not audio_path:
        return {"error": "Failed to extract audio."}
        
    # Step 2: Transcribe and Search
    print("\n--- STEP 2: TRANSCRIPTION & SEARCH ---")
    timestamp, matched_text = find_phrase_timestamp(audio_path, target_phrase, threshold=threshold)
    
    if timestamp < 0:
        return {"error": "Phrase not found in the video."}
        
    # Step 3: Extract Frame from Network
    print("\n--- STEP 3: NETWORK FRAME CAPTURE ---")
    image_path, actual_fps = extract_frame(video_url, timestamp)
    
    if not image_path:
        return {"error": "Failed to capture video frame."}
        
    # Calculate exact frame number using the true FPS of the video
    exact_frame = int(timestamp * actual_fps)
    
    hours = int(timestamp // 3600)
    minutes = int((timestamp % 3600) // 60)
    seconds = timestamp % 60
    formatted_time = f"{hours:02d}:{minutes:02d}:{seconds:06.3f}"
    
    return {
        "success": True,
        "timestamp": formatted_time,
        "raw_timestamp": timestamp,
        "frame": exact_frame,
        "fps": actual_fps,
        "text": matched_text.strip(),
        "image_path": image_path,
        "processing_time_sec": round(time.time() - total_start, 2)
    }

def main():
    parser = argparse.ArgumentParser(description="Find the exact frame of a spoken phrase in a video.")
    parser.add_argument("--url", type=str, required=True, help="URL of the video (YouTube, OK.ru, etc)")
    parser.add_argument("--phrase", type=str, required=True, help="The exact phrase to search for")
    
    args = parser.parse_args()
    
    result = run_pipeline(args.url, args.phrase, threshold=85)
    
    if "error" in result:
        print(f"\nPipeline aborted: {result['error']}")
        sys.exit(1)
        
    print("\n" + "=" * 70)
    print("PIPELINE SUCCESS")
    print("=" * 70)
    
    # FINAL OUTPUT BLOCK (Exact requested format)
    print(f"Timestamp : {result['timestamp']}")
    print(f"Frame : {result['frame']} (Calculated via {result['fps']} FPS)")
    print(f'Text : "{result["text"]}"')
    
    print("\n" + "-" * 70)
    print(f"Total Pipeline Time: {result['processing_time_sec']} seconds")
    print(f"Final Image Saved: {result['image_path']}")
    print("-" * 70)

if __name__ == "__main__":
    main()
