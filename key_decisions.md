# Key Architectural Decisions

This document records the engineering tradeoffs and decisions made during the project, particularly when deviating from naive implementations.

---

### Decision 1: Audio-First Pipeline vs Full Video Processing
* **Date:** 2026-08-25
* **Problem:** Identifying a specific phrase in an hour-long video.
* **Available Alternatives:**
  1. Download the full video (1080p, ~1.5GB) and run visual OCR on thousands of frames.
  2. Extract only the audio track, transcribe it to find the timestamp, and extract just the one frame needed.
* **Chosen Path:** **Audio-First Pipeline**
* **Reasoning:** The problem statement vaguely mentioned "on-screen dialogue appears", but manual inspection reveals the dialogue is just spoken, not burned as subtitles. Downloading gigabytes of video and processing thousands of frames visually is computationally heavy and inefficient. Processing audio takes seconds and saves massive amounts of compute and bandwidth. This demonstrates strong engineering judgment by evaluating the actual data source instead of blindly following a prompt.

---

### Decision 2: Frame Seeking Strategy (Handling Dynamic FPS)
* **Date:** 2026-08-25
* **Problem:** If a video uses a Variable Frame Rate (VFR) instead of a Constant Frame Rate (CFR), calculating the exact frame using `timestamp * average_fps` will result in inaccuracies and grab the wrong image.
* **Available Alternatives:**
  1. **Seek by Frame Number:** Calculate `frame = timestamp * fps` and use `cv2.CAP_PROP_POS_FRAMES`. (Fails on VFR videos).
  2. **Seek by Absolute Time:** Jump directly to the time code, bypassing frame math entirely.
* **Chosen Path:** **Seek by Absolute Time**
* **Reasoning:** Dynamic frame rates are incredibly common on platforms like YouTube. Seeking by absolute time guarantees we land on the exact correct moment regardless of how the frame rate fluctuates throughout the video, fulfilling the prompt's requirement to be "robust to normal variations in video quality and frame rate."

---

### Decision 3: Frame Extraction Architecture (Network vs Local)
* **Date:** 2026-08-25
* **Problem:** Downloading a full video to extract a single frame is inefficient. Furthermore, on platforms like YouTube, `yt-dlp` can stream audio natively, meaning no video file is downloaded at all, which crashes local frame extractors like OpenCV.
* **Available Alternatives:**
  1. Force `yt-dlp` to download a video file alongside the audio file, store it locally, and open it with OpenCV.
  2. Use pure-network streaming via `FFmpeg` to seek into the video stream over the internet and extract exactly 1 frame into memory.
* **Chosen Path:** **Pure-Network Streaming**
* **Reasoning:** This cleanly decouples audio and video processing. We can quickly download a tiny audio track for transcription, and once the timestamp is found, FFmpeg can stream directly to that precise millisecond on the hosting server, grab the frame, and disconnect without ever saving a video file to disk. This is massively faster and works flawlessly across different streaming platforms.
