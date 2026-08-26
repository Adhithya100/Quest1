# Video Dialogue Frame Extractor

This project finds the exact video frame where a specific dialogue is spoken and extracts it as an image. It uses an Audio-First architecture to optimize performance and reduce computational overhead.

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd <your-repo-directory>
   ```

2. **Create a Virtual Environment (Recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the Virtual Environment:**
   * **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   * **Mac/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Environment Variables:**
   * Copy the `.env.example` file and rename it to `.env`.
   * Add any required API keys to your `.env` file (currently none are strictly required as we use local models, but the structure is in place).

## How to Run

### 1. Web Interface (Recommended)
Launch the beautifully designed web UI to search for dialogues directly in your browser:
```bash
uvicorn app:app --reload
```
Then, open your browser and navigate to: **http://localhost:8000**

### 2. Command Line Interface (CLI)
You can also run the pipeline directly from your terminal without the web server:
```bash
python main.py --url "<video_url>" --phrase "<target_phrase>"
```

## Documentation
* `design_document.md`: Architectural decisions and approach.
* `key_decisions.md`: Log of technical choices and alternatives.
* `project_rules.md`: Collaboration guidelines.
* `prompt_log.md`: History of LLM prompts used to build this repo.
