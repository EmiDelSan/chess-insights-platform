import os
import logging
from extractor import YouTubeExtractor
from transformer import DataTransformer
from loader import Neo4jLoader

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("BotHunter.Main")

CHANNELS_TO_ANALYZE = [
    {"name": "Círculo de Ajedrez José Raúl Capablanca", "id": "UC2_vIPPZtRtu5I9bfS62GQw"},
    {"name": "ReyDama", "id": "UC57oJZV35AMz9CUbsiUXlcQ"},
    {"name": "Rey Enigma", "id": None}, 
    {"name": "The Zugzwang Blog", "id": None}
]

def main():
    api_key = os.getenv("YOUTUBE_API_KEY")
    db_uri = os.getenv("DB_URI")
    db_user = os.getenv("DB_USER")
    db_pass = os.getenv("DB_PASS")

    extractor = YouTubeExtractor(api_key)
    loader = Neo4jLoader(db_uri, db_user, db_pass)
    transformer = DataTransformer()

    try:
        loader.connect()

        for channel_info in CHANNELS_TO_ANALYZE:
            c_name = channel_info["name"]
            c_id = channel_info["id"]

            if not c_id:
                logger.info(f"Buscando ID para el canal: {c_name}...")
                c_id = extractor.get_channel_id_by_name(c_name)
                if not c_id:
                    logger.warning(f"No se encontró el canal {c_name}, saltando.")
                    continue
            
            logger.info(f"Procesando Canal: {c_name} ({c_id})")

            videos = extractor.get_recent_videos(c_id, limit=5)
            
            for raw_video in videos:
                video_data = transformer.process_video(raw_video, c_id)
                loader.save_video(video_data, c_name)
                
                logger.info(f"Video: {video_data.title[:30]}... ({video_data.comments_count} comms)")

                comment_gen = extractor.stream_comments(video_data.id, max_results=50)
                count = 0
                for raw_comment in comment_gen:
                    comment_data = transformer.process_comment(raw_comment, video_data.id)
                    loader.save_comment(comment_data)
                    count += 1
                
                logger.info(f"Guardados {count} comentarios.")

    except Exception as e:
        logger.critical(f"Error Crítico: {e}")
    finally:
        loader.close()
        logger.info("Proceso ETL Finalizado.")

if __name__ == "__main__":
    main()