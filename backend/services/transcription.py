from openai import OpenAI
from config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)


def transcribe_audio(file_path: str) -> str:
    """
    Transcribes an audio file using OpenAI's Whisper API.
    Swap this function's internals to use Azure Speech or Google STT
    without touching the rest of the pipeline.
    """
    with open(file_path, "rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            model=settings.WHISPER_MODEL,
            file=audio_file,
            response_format="text",
        )
    return transcript
