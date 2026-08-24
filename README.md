# Meeting Summarizer

Transcribe meeting audio and generate action-oriented summaries — key decisions
and action items — using ASR + LLM.

## Features

- Upload meeting audio (mp3, wav, m4a, mp4)
- Transcription via OpenAI Whisper API (swappable for Azure/Google Speech)
- LLM-based summarization with map-reduce chunking for long meetings
- Structured output: summary, key decisions, action items (task/owner/deadline/priority)
- Streamlit frontend to upload and review results
- SQLite-backed storage with meeting history

## Architecture

Audio Upload → FastAPI → Whisper ASR → Transcript → LLM Summarization (map-reduce) → SQLite → Streamlit UI

## Setup

### 1. Clone and install backend

\`\`\`bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
\`\`\`

### 2. Configure environment

\`\`\`bash
cp .env.example .env
# add your OPENAI_API_KEY
\`\`\`

### 3. Run the backend

\`\`\`bash
uvicorn main:app --reload --port 8000
\`\`\`

API docs available at `[localhost](http://localhost:8000/docs)`.

### 4. Run the frontend

\`\`\`bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
\`\`\`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/meetings/upload` | Upload audio, starts async processing |
| GET | `/meetings` | List all meetings |
| GET | `/meetings/{id}` | Get transcript, summary, action items |
| DELETE | `/meetings/{id}` | Delete a meeting |

## LLM Prompt Design

Summarization uses a two-stage map-reduce prompt:

1. **Map** — each transcript chunk is independently distilled into raw notes
   (discussion points, decisions, tasks), preventing context-window overflow
   on long meetings.
2. **Reduce** — all chunk notes are merged by a second prompt that deduplicates,
   assigns priority, and forces valid JSON output:

   \`\`\`json
   {
     "summary": "...",
     "key_decisions": ["..."],
     "action_items": [
       {"task": "...", "owner": "...", "deadline": "...", "priority": "High"}
     ]
   }
   \`\`\`

Forcing structured JSON (via `response_format: json_object`) avoids brittle
regex-parsing of free-form LLM text and keeps the frontend rendering simple.

## Swapping ASR Providers

All transcription logic is isolated in `backend/services/transcription.py`.
To use Azure Speech or Google Speech-to-Text instead of Whisper, replace the
body of `transcribe_audio()` — no other file needs to change.

## Known Limitations

- Background processing uses FastAPI `BackgroundTasks` (in-process), fine for
  a demo/single-instance deployment; swap for Celery + Redis for production scale.
- No speaker diarization (who said what) — Whisper's plain transcription API
  doesn't separate speakers; this would require a diarization-capable ASR
  (e.g., AssemblyAI or Azure's conversation transcription).
- No authentication layer — add before exposing publicly.

## Future Improvements

- Speaker diarization for "who said what"
- Real-time streaming transcription
- Export summary as PDF/email
- Slack/Notion integration for auto-posting action items
