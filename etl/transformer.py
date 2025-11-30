from dataclasses import dataclass
from typing import Dict, Any
from textblob import TextBlob

# --- DTOs ---
@dataclass
class VideoData:
    id: str
    title: str
    channel_id: str
    published_at: str
    views: int
    likes: int
    comments_count: int

@dataclass
class CommentData:
    video_id: str
    author_id: str
    author_name: str
    text: str
    published_at: str
    sentiment_polarity: float
    sentiment_subjectivity: float

class DataTransformer:
    @staticmethod
    def _normalize_slang(text: str) -> str:
        """
         Reemplaza jerga local por palabras estándar
        """
        replacements = {
            "brutal": "excelente",
            "bestial": "maravilloso",
            "crac": "genio",
            "crack": "maestro",
            "máquina": "experto",
            "locura": "fascinante"
        }
        text_lower = text.lower()
        for slang, standard in replacements.items():
            text_lower = text_lower.replace(slang, standard)
        return text_lower

    @staticmethod
    def process_video(raw_video: Dict[str, Any], channel_id: str) -> VideoData:
        return VideoData(
            id=raw_video['id'],
            title=raw_video['title'],
            channel_id=channel_id,
            published_at=raw_video['published_at'],
            views=raw_video['view_count'],
            likes=raw_video['like_count'],
            comments_count=raw_video['comment_count']
        )

    @staticmethod
    def process_comment(raw_item: Dict[str, Any], video_id: str) -> CommentData:
        snippet = raw_item['snippet']['topLevelComment']['snippet']
        original_text = snippet.get('textDisplay', '')
        
        clean_text_for_ai = DataTransformer._normalize_slang(original_text)
        
        blob = TextBlob(clean_text_for_ai)
        
        auth_id = "unknown"
        if 'authorChannelId' in snippet:
             auth_id = snippet['authorChannelId']['value']

        return CommentData(
            video_id=video_id,
            author_id=auth_id,
            author_name=snippet.get('authorDisplayName', 'Anonymous'),
            text=original_text, 
            published_at=snippet.get('publishedAt', ''),
            sentiment_polarity=blob.sentiment.polarity,
            sentiment_subjectivity=blob.sentiment.subjectivity
        )