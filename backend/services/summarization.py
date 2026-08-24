import json
from openai import OpenAI
from config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

MAP_PROMPT = """You are analyzing one segment of a longer meeting transcript.
Extract only what is explicitly stated in this segment — do not invent information.

Return concise notes covering:
- Key discussion points
- Any decisions made
- Any tasks, commitments, or follow-ups mentioned (include owner and deadline if stated)

Segment:
---
{chunk}
---

Notes:"""

REDUCE_PROMPT = """You are an expert meeting analyst. Below are notes extracted from
consecutive segments of the same meeting. Combine them into a single, coherent output.

Rules:
- Do not duplicate decisions or tasks that appear in multiple segments.
- Only include action items that have a clear task description.
- If an owner or deadline is not mentioned, use "Unassigned" / "Not specified".
- Assign a priority (High/Medium/Low) based on urgency language used in the notes.
- Write the summary in plain, professional language, 3-6 sentences.

Segment notes:
---
{notes}
---

Return ONLY valid JSON in this exact structure:
{{
  "summary": "string",
  "key_decisions": ["string", ...],
  "action_items": [
    {{"task": "string", "owner": "string", "deadline": "string", "priority": "High|Medium|Low"}}
  ]
}}"""


def _chunk_text(text: str, max_chars: int) -> list[str]:
    return [text[i:i + max_chars] for i in range(0, len(text), max_chars)]


def _call_llm(prompt: str, json_mode: bool = False) -> str:
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(
        model=settings.SUMMARY_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        **kwargs,
    )
    return response.choices[0].message.content


def summarize_transcript(transcript: str) -> dict:
    """
    Map-reduce summarization:
    1. Split long transcripts into chunks.
    2. Extract notes from each chunk independently (map).
    3. Merge all notes into one structured JSON summary (reduce).
    """
    chunks = _chunk_text(transcript, settings.MAX_CHUNK_CHARS)

    # Map step — summarize each chunk into raw notes
    chunk_notes = []
    for chunk in chunks:
        notes = _call_llm(MAP_PROMPT.format(chunk=chunk))
        chunk_notes.append(notes)

    combined_notes = "\n\n".join(chunk_notes)

    # Reduce step — merge notes into final structured output
    raw_json = _call_llm(REDUCE_PROMPT.format(notes=combined_notes), json_mode=True)

    try:
        result = json.loads(raw_json)
    except json.JSONDecodeError:
        # Fallback if the model returns malformed JSON
        result = {
            "summary": raw_json,
            "key_decisions": [],
            "action_items": [],
        }

    result.setdefault("summary", "")
    result.setdefault("key_decisions", [])
    result.setdefault("action_items", [])
    return result
