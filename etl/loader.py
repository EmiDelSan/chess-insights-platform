import logging
import time
from neo4j import GraphDatabase
from transformer import VideoData, CommentData

logger = logging.getLogger("BotHunter.Loader")

class Neo4jLoader:
    def __init__(self, uri, user, password):
        self._uri = uri
        self._auth = (user, password)
        self._driver = None

    def connect(self):
        for i in range(15):
            try:
                self._driver = GraphDatabase.driver(self._uri, auth=self._auth)
                self._driver.verify_connectivity()
                logger.info("Conectado a Neo4j")
                return
            except Exception:
                logger.warning(f"Esperando a Neo4j (Intento {i+1}/15)...")
                time.sleep(2)
        raise ConnectionError("No se pudo conectar a Neo4j")

    def close(self):
        if self._driver:
            self._driver.close()

    def save_video(self, video: VideoData, channel_name: str):
        """Guarda el nodo Video con sus métricas."""
        query = """
        MERGE (c:Canal {id: $cid})
        ON CREATE SET c.nombre = $cname
        
        MERGE (v:Video {id: $vid})
        ON CREATE SET v.titulo = $vtitle, v.fecha = $vdate
        SET v.views = $views, v.likes = $likes, v.num_comments = $comms
        
        MERGE (v)-[:PERTENECE_A]->(c)
        """
        with self._driver.session() as session:
            session.run(query, cid=video.channel_id, cname=channel_name,
                        vid=video.id, vtitle=video.title, vdate=video.published_at,
                        views=video.views, likes=video.likes, comms=video.comments_count)

    def save_comment(self, comment: CommentData):
        """Guarda el comentario y el usuario."""
        query = """
        MATCH (v:Video {id: $vid})
        MERGE (u:Usuario {id: $uid})
        ON CREATE SET u.nombre = $uname
        
        MERGE (u)-[r:COMENTO_EN]->(v)
        SET r.texto = $text,
            r.sentimiento = $sent,
            r.subjetividad = $subj,
            r.fecha = $date
        """
        with self._driver.session() as session:
            session.run(query, vid=comment.video_id, uid=comment.author_id,
                        uname=comment.author_name, text=comment.text,
                        sent=comment.sentiment_polarity, subj=comment.sentiment_subjectivity,
                        date=comment.published_at)