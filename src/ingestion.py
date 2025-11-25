import re
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound

def get_video_id(url):
    """Extracts video ID from YouTube URL."""
    # Examples:
    # https://www.youtube.com/watch?v=VIDEO_ID
    # https://youtu.be/VIDEO_ID
    pattern = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    return None

def get_transcript(video_url):
    """Fetches transcript for a given YouTube URL."""
    video_id = get_video_id(video_url)
    if not video_id:
        raise ValueError("Invalid YouTube URL")

    try:
        # Using the instantiated API approach for this version
        api = YouTubeTranscriptApi()
        transcript_obj = api.fetch(video_id)
        
        # Convert objects to list of dicts
        transcript_data = []
        if hasattr(transcript_obj, 'snippets'):
            for snippet in transcript_obj.snippets:
                transcript_data.append({
                    'text': snippet.text,
                    'start': snippet.start,
                    'duration': snippet.duration
                })
            return transcript_data
        else:
            # Fallback if structure is different
            print("Warning: Unexpected transcript structure.")
            return None

    except (TranscriptsDisabled, NoTranscriptFound) as e:
        print(f"Error: Could not retrieve transcript. {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def chunk_transcript(transcript, chunk_size=5):
    """Groups transcript items into chunks."""
    if not transcript:
        return []

    chunks = []
    for i in range(0, len(transcript), chunk_size):
        group = transcript[i:i+chunk_size]
        
        text = " ".join([item['text'] for item in group])
        start = group[0]['start']
        end = group[-1]['start'] + group[-1]['duration']
        
        chunks.append({
            'text': text,
            'start': start,
            'end': end
        })
    
    return chunks
