# Project Task: YouTube Video Fact-Checker & Hallucination Detector ("TubeTruth")

**Objective:** Build a Python-based system that takes a YouTube URL, extracts the transcript, identifies factual claims, and verifies them against real-time web data using Tavily API to detect hallucinations/misinformation.

**Target Audience:** B.Tech Final Year Project Evaluators / General Users.
**Team Size:** 4 Members.

---

## 🟢 Phase 1: Environment & Infrastructure Setup
**Goal:** Ensure all team members have the same development environment and API access.

* [ ] **Repository Setup:** Create a GitHub repository. Initialize `main` and `dev` branches.
* [ ] **API Key Management:**
    * [ ] Register for **Tavily AI** (Search API).
    * [ ] Register for an LLM Provider (OpenAI API, Gemini API, or Groq for free open-source models).
    * [ ] Create a `.env` file template (do not commit keys to GitHub) containing:
        * `TAVILY_API_KEY`
        * `LLM_API_KEY`
* [ ] **Dependencies:** Create a `requirements.txt` file including:
    * `youtube-transcript-api` (For fetching captions)
    * `langchain` & `langchain-community` (For flow control)
    * `tavily-python` (For verification)
    * `faiss-cpu` (Optional: For vector storage if handling long videos)
    * `pydantic` (For structured data validation)

---

## 🟡 Phase 2: Data Ingestion (The "Ears")
**Goal:** Successfully extract text from a YouTube video URL.

* [ ] **Basic Extraction:** Implement a function to fetch the transcript using the video ID.
* [ ] **Timestamp Preservation:** Ensure the data structure retains the "start time" for every sentence (Crucial for the final report).
    * *Format:* `[{'text': '...', 'start': 12.5}, ...]`
* [ ] **Error Handling:** Implement `try-except` blocks for:
    * Videos with no captions/subtitles.
    * Auto-generated captions vs. Manual captions.
* [ ] **Text Chunking:** Implement logic to group short caption fragments into full meaningful sentences or paragraphs (approx. 3-5 sentences per chunk) to avoid feeding broken context to the LLM.

---

## 🟠 Phase 3: The Processing Core (The "Brain")
**Goal:** Separate "fluff" (intros, opinions) from "facts" and verify them.

### 3.1 Claim Extraction (Prompt Engineering)
* [ ] **Prompt Design:** Write a System Prompt that instructs the LLM to:
    * Input: A chunk of transcript text.
    * Task: Extract *only* objective, verifiable claims (e.g., "Python was released in 1991").
    * Constraint: Ignore opinions ("Python is the best language") and self-promotion ("Subscribe to my channel").
    * Output: JSON format with `claim` and `original_timestamp`.
* [ ] **Pipeline Integration:** Connect the "Chunking" output to this "Extraction" prompt.

### 3.2 Search Query Generation
* [ ] **Query Logic:** Create a function that converts an extracted claim into a search-optimized query.
    * *Example:* Claim: "Elon Musk bought Twitter in 2020." -> Query: "When did Elon Musk buy Twitter?"

### 3.3 Verification (Tavily Integration)
* [ ] **Search Implementation:** Pass the generated query to Tavily API.
* [ ] **Context Aggregation:** detailed in previous plan, concatenate top 3 search snippets into a "Evidence Block."

---

## 🔴 Phase 4: The Judgment & Reporting
**Goal:** Compare the YouTuber's claim against the Evidence Block.

* [ ] **The Judge Prompt:** Write a prompt for the Verification LLM:
    * *Inputs:* "Claim", "Evidence Block".
    * *Logic:* Compare semantic meaning.
    * *Output Categories:* `VERIFIED` (True), `HALLUCINATION` (False), `UNVERIFIABLE` (No data found).
    * *Requirement:* If False, provide the *Correct Information* and the *Source URL*.
* [ ] **Result Storage:** Save the analysis to a local Database (SQLite/JSON) for persistence.
* [ ] **Final Output Formatter:** Create a script that prints a readable report:
    * `[04:15] ❌ CLAIM: "The Earth is flat." -> FACT CHECK: False. Earth is an oblate spheroid. (Source: nasa.gov)`

---

## 🔵 Phase 5: Testing & Demo Preparation
**Goal:** Ensure the project looks impressive for the final presentation.

* [ ] **Test Cases:**
    * Run on a "Tech News" video (High accuracy expected).
    * Run on a "Flat Earth/Conspiracy" video (Expect high hallucination detection).
    * Run on a "Coding Tutorial" (Check for deprecated syntax claims).
* [ ] **Performance Tuning:** Measure how long it takes to process a 10-minute video. Optimize chunk sizes if it's too slow.
* [ ] **Documentation:** Write a `README.md` explaining how to run the script.

---

## 👥 Team Task Distribution

### 👤 Member 1: Backend Lead (The "Ears")
* **Primary Task:** YouTube Transcript API implementation & Text Chunking.
* **Secondary Task:** Handling video URLs and error management (No captions found).

### 👤 Member 2: AI Engineer A (Extraction)
* **Primary Task:** Prompt Engineering for **Claim Extraction**. Making sure the AI ignores "Subscribe" requests and "Opinions."
* **Secondary Task:** JSON parsing of LLM outputs.

### 👤 Member 3: AI Engineer B (Verification)
* **Primary Task:** Tavily Search integration and **The Judge Prompt**.
* **Secondary Task:** Ensuring the "Correction" logic cites the specific URL found by Tavily.

### 👤 Member 4: Integration & Database
* **Primary Task:** Stitching all functions together (Main Loop).
* **Secondary Task:** Saving results to SQLite and formatting the final "Timestamped Report" for the user.