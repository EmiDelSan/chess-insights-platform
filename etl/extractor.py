import logging
from typing import List, Dict, Any, Generator, Optional
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger("BotHunter.Extractor")

class YouTubeExtractor:
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("API Key es obligatoria")
        self._service = build('youtube', 'v3', developerKey=api_key)

    def get_channel_id_by_name(self, channel_name: str) -> Optional[str]:
        """Busca el ID de un canal dado su nombre."""
        try:
            request = self._service.search().list(
                part="id", q=channel_name, type="channel", maxResults=1
            )
            response = request.execute()
            items = response.get('items', [])
            if items:
                return items[0]['id']['channelId']
            return None
        except HttpError as e:
            logger.error(f"Error buscando canal {channel_name}: {e}")
            return None

    def get_recent_videos(self, channel_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Obtiene videos recientes con sus estadísticas (Vistas, Likes)."""
        videos = []
        try:
            search_req = self._service.search().list(
                part="id", channelId=channel_id, maxResults=limit, order="date", type="video"
            )
            search_res = search_req.execute()
            video_ids = [item['id']['videoId'] for item in search_res.get('items', [])]

            if not video_ids:
                return []

            stats_req = self._service.videos().list(
                part="snippet,statistics", id=','.join(video_ids)
            )
            stats_res = stats_req.execute()

            for item in stats_res.get('items', []):
                stats = item['statistics']
                videos.append({
                    'id': item['id'],
                    'title': item['snippet']['title'],
                    'published_at': item['snippet']['publishedAt'],
                    'view_count': int(stats.get('viewCount', 0)),
                    'like_count': int(stats.get('likeCount', 0)),
                    'comment_count': int(stats.get('commentCount', 0))
                })
            
            return videos

        except HttpError as e:
            logger.error(f"Error obteniendo videos para canal {channel_id}: {e}")
            return []

    def stream_comments(self, video_id: str, max_results: int = 100) -> Generator[Dict[str, Any], None, None]:
        """Generador (yield) de comentarios para eficiencia de memoria."""
        fetched = 0
        next_page = None
        
        while fetched < max_results:
            try:
                request = self._service.commentThreads().list(
                    part="snippet", videoId=video_id, maxResults=100,
                    pageToken=next_page, textFormat="plainText"
                )
                response = request.execute()
                
                items = response.get('items', [])
                if not items:
                    break

                for item in items:
                    yield item
                    fetched += 1
                    if fetched >= max_results:
                        return

                next_page = response.get('nextPageToken')
                if not next_page:
                    break
                    
            except HttpError as e:
                logger.warning(f"Comentarios desactivados o error en video {video_id}: {e}")
                break