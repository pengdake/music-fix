from pydantic import BaseModel, ConfigDict

class MusicMetadata(BaseModel):
    artist: str
    title: str
    score: int
    MUSICBRAINZ_RECORDINGID: str

# dir(search_results['KugouMusicClient'][0])
# ['album', 'bitrate', 'channels', 'chunk_size', 'codec', 'cover_url', 'default_download_cookies', 'default_download_headers', 'download_url', 'download_url_status', 'downloaded_contents', 'duration', 'duration_s', 'episodes', 'ext', 'fieldnames', 'file_size', 'file_size_bytes', 'fromdict', 'get', 'identifier', 'largerthan', 'legalizepathlength', 'lyric', 'protocol', 'raw_data', 'root_source', 'samplerate', 'save_path', 'singers', 'song_name', 'source', 'todict', 'update', 'with_valid_download_url', 'work_dir']

class MusicInfo(BaseModel):
    model_config = ConfigDict(extra="ignore")
    cover_url: str
    download_url: str
    duration: str
    ext: str
    file_size: str
    identifier: str
    lyric: str
    singers: str
    song_name: str
    source: str
