# Design and Architecture Document

## Goal
Identify the exact video frame where the dialogue "My mind rebels at stagnation" is spoken in a given video URL, and output the timestamp, frame number, extracted text, and the corresponding frame image.

## Approach: The Audio-First Architecture
Because the target dialogue is spoken rather than burned into the screen as visual text, processing thousands of video frames through an OCR model is computationally wasteful and error-prone. Instead, we use an **Audio-First Architecture** to index the audio track, find the exact timestamp of the spoken phrase, and then jump to the exact video frame.

### 1. Audio Extraction
We use `yt-dlp` to stream and extract *only* the audio track. This prevents downloading gigabytes of unnecessary video data, making the solution fast and lightweight.

### 2. Transcription & Text Extraction
We use `faster-whisper` to transcribe the audio. Whisper provides highly accurate text extraction along with precise word-level and segment-level timestamps. 

### 3. Determining Where to Look (Search Strategy)
To locate the exact moment in the video, we search through the Whisper transcription segments. We use `thefuzz` (fuzzy string matching) to compare each transcribed segment against our target phrase: "My mind rebels at stagnation". 
* **Handling Ambiguity:** If the transcription is slightly inaccurate due to background noise or accents, fuzzy matching allows us to still find the correct segment by setting a confidence threshold (e.g., 85%). If multiple segments match, we return the one with the highest confidence score or flag it for review.

### 4. Determining the Relevant Frame
Once we have the exact `start_time` (in seconds) of the dialogue from Whisper, we pass it to our Network Extractor. 
We use `yt-dlp` to fetch the direct streaming URL of the video (without downloading it). We then pass this URL to `FFmpeg` with a fast-seek flag (`-ss`). FFmpeg connects directly to the server, jumps immediately to the absolute timestamp, downloads a single video frame over the network, and disconnects. This is massively faster than local processing and mathematically bypasses any Variable Frame Rate (VFR) syncing issues since we seek by absolute time rather than counting frames.

---

## Evaluation Requirements Checklist

This repository contains all necessary documents to satisfy the evaluation criteria:
- [x] **Prompts Used:** All LLM prompts used to assist in this project are documented chronologically in `prompt_log.md`.
- [x] **Design Document:** This document serves as the architectural explanation.
- [x] **Determining where to look:** Explained in section 3 (Search Strategy).
- [x] **Determining the relevant frame:** Explained in section 4 (Determining the Relevant Frame).
- [x] **How text is extracted:** Explained in section 2 (Transcription).
- [x] **Handling ambiguity:** Explained in section 3 (Handling Ambiguity via Fuzzy Matching).
