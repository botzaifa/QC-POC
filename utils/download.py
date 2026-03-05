# utils/download.py

import os
import requests
from urllib.parse import urlparse


DOWNLOAD_DIR = "assets/data/downloads"


class VideoDownloadError(Exception):
    """Custom exception for video download failures."""
    pass


def download_video_from_url(
    url: str,
    timeout: int = 60,
    max_size_mb: int = 500
) -> tuple[str, str]:
    """
    Downloads a video from a direct URL and saves it to assets/data/downloads.

    Args:
        url (str): Direct video URL
        timeout (int): Request timeout
        max_size_mb (int): Maximum allowed file size

    Returns:
        tuple[str, str]: (file_path, filename)
    """

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    try:
        response = requests.get(url, stream=True, timeout=timeout)
        response.raise_for_status()
    except Exception as e:
        raise VideoDownloadError(f"Failed to fetch URL: {e}")

    content_type = response.headers.get("content-type", "")
    if "video" not in content_type:
        raise VideoDownloadError(
            f"URL does not appear to be a video. Content-Type: {content_type}"
        )

    content_length = response.headers.get("content-length")
    if content_length:
        size_mb = int(content_length) / (1024 * 1024)
        if size_mb > max_size_mb:
            raise VideoDownloadError(
                f"Video exceeds size limit ({size_mb:.2f}MB > {max_size_mb}MB)"
            )

    parsed = urlparse(url)
    filename = os.path.basename(parsed.path) or "downloaded_video.mp4"

    file_path = os.path.join(DOWNLOAD_DIR, filename)

    try:
        with open(file_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
    except Exception as e:
        raise VideoDownloadError(f"Failed while writing file: {e}")

    return file_path, filename