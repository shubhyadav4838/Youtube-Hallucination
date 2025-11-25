# TubeTruth: YouTube Video Fact-Checker

TubeTruth is an AI-powered tool that "watches" YouTube videos for you, extracts factual claims, and verifies them against real-time web data using the Tavily Search API.

## Features
- **Transcript Extraction:** Automatically fetches transcripts from YouTube videos.
- **Claim Extraction:** Uses Google Gemini (LLM) to identify objective, verifiable claims.
- **Fact Verification:** Searches the web using Tavily API to find evidence.
- **Hallucination Detection:** Compares claims against evidence to detect misinformation.
- **Report Generation:** Produces a clear, timestamped report of verified and unverified claims.

## Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd TubeTruth
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables:**
   - Create a `.env` file in the project root.
   - Add your API keys:
     ```
     TAVILY_API_KEY=your_tavily_api_key
     GOOGLE_API_KEY=your_google_api_key
     ```

## Usage

Run the main script:
```bash
python main.py
```

By default, it processes a test video ("Me at the zoo"). You can modify the `test_url` in `main.py` to check other videos.

## Known Issues
- **Tavily API Timeout:** In some network environments, the Tavily API connection may time out. The system handles this by marking claims as `UNVERIFIABLE`.

## Project Structure
- `src/ingestion.py`: Handles video transcript fetching and chunking.
- `src/processing.py`: Manages LLM interactions for claim extraction and query generation.
- `src/verification.py`: Integrates with Tavily for search and performs judgment.
- `src/reporting.py`: Formats and saves the final report.
- `main.py`: The main orchestration script.
