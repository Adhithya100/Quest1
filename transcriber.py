import os
import time
from collections import deque
from faster_whisper import WhisperModel
from thefuzz import fuzz

def find_phrase_timestamp(audio_path: str, target_phrase: str, threshold: int = 85) -> float:
    """
    Transcribes the audio file and fuzzy searches for the target phrase.
    Returns the start timestamp (in seconds) of the best matching segment.
    """
    total_start_time = time.time()

    print(f"Loading Whisper AI model (base, CPU, int8)...")
    # Using INT8 on CPU to ensure it runs safely without requiring a high-end GPU
    load_start = time.time()
    model = WhisperModel("base", device="cpu", compute_type="int8")
    print(f"[Timer] Model loaded in {time.time() - load_start:.2f} seconds.")
    
    print(f"Transcribing {audio_path}... (this may take a moment)")
    transcribe_start = time.time()
    # word_timestamps=True gives us extreme precision down to the exact millisecond a specific word is spoken
    segments, info = model.transcribe(audio_path, beam_size=5, word_timestamps=True)
    
    print(f"Transcription language detected: {info.language} (Probability: {info.language_probability:.2f})")
    print(f"Searching for phrase: '{target_phrase}' (Threshold: {threshold}%)")
    print("-" * 50)
    
    target_phrase_lower = target_phrase.lower()
    target_words = target_phrase_lower.split()
    
    # Calculate the sliding window size (+3 buffer for random inserted words like 'Mr.')
    window_size = len(target_words) + 3
    if window_size < 4:
        window_size = 4
        
    word_window = deque(maxlen=window_size)
    
    best_match_time = -1.0
    best_match_score = 0
    best_match_text = ""
    found_strong_match = False
    
    for segment in segments:
        segment_highest_score = 0
        segment_best_window = ""
        
        if not segment.words:
            print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
            continue
            
        for w in segment.words:
            word_window.append(w)
            
            # Reconstruct the window text by joining the recent words
            window_text = " ".join([word.word.strip() for word in word_window]).lower()
            
            # token_set_ratio is mathematically perfect for Sliding Windows. 
            # It ignores extra words (like "Mr.") but heavily punishes missing target words.
            score = fuzz.token_set_ratio(target_phrase_lower, window_text)
            
            if score > segment_highest_score:
                segment_highest_score = score
                segment_best_window = window_text
            
            if score > best_match_score and score >= threshold:
                best_match_score = score
                best_match_text = window_text
                
                # Default to the first word in the window, but try to refine it!
                exact_start_time = word_window[0].start 
                first_target_word = target_words[0]
                
                for window_word in word_window:
                    clean_word = window_word.word.strip().lower()
                    # If this specific word closely matches the first word of our target phrase
                    if fuzz.ratio(first_target_word, clean_word) > 75:
                        exact_start_time = window_word.start
                        break
                        
                best_match_time = exact_start_time
                
                # If we find an incredibly strong match (>= 90%), break early to save processing time!
                if score >= 90:
                    print(f"\nStrong match found ({score}%)! Stopping transcription early.")
                    print(f"   [Sliding Window Precision: Pinned exact start at '{window_word.word.strip()}' -> {exact_start_time:.2f}s]")
                    found_strong_match = True
                    break
                    
        # Print progress so the user can visually track the AI's internal scoring!
        if segment_highest_score > 50:
            print(f"[Score: {segment_highest_score:02d}] [{segment.start:.2f}s -> {segment.end:.2f}s] {segment_best_window}")
        else:
            print(f"[{segment.start:.2f}s -> {segment.end:.2f}s] {segment.text}")
            
        if found_strong_match:
            break
                
    print("-" * 50)
    transcribe_end = time.time()
    print(f"[Timer] Transcription & Search completed in {transcribe_end - transcribe_start:.2f} seconds.")
    print(f"[Timer] Total Pipeline Time (Transcriber): {transcribe_end - total_start_time:.2f} seconds.")
    
    if best_match_time >= 0:
        print(f"SUCCESS: Target phrase found!")
        print(f"Best Match Text: '{best_match_text}'")
        print(f"Timestamp: {best_match_time:.2f} seconds")
        print(f"Confidence Score: {best_match_score}/100")
        return best_match_time, best_match_text
    else:
        print(f"FAILED: Target phrase not found. Best match was '{best_match_text}' with score {best_match_score}/100")
        return -1.0, ""

# Quick test block to ensure it works independently
if __name__ == "__main__":
    test_audio = "temp/audio.wav"
    test_phrase = "My mind rebels at stagnation"
    
    if not os.path.exists(test_audio):
        print(f"Error: {test_audio} not found. Run audio_extractor.py first.")
    else:
        find_phrase_timestamp(test_audio, test_phrase)
