from musicdl import musicdl
import json

DEFAULT_MUSIC_SOURCES = ["MiguMusicClient", "NeteaseMusicClient", "QQMusicClient", "KuwoMusicClient", "KugouMusicClient"]
INIT_MUSIC_CLIENTS_CFG = {
    "MiguMusicClient": {"work_dir": "outputs/migu", 'search_size_per_source': 30},
    "NeteaseMusicClient": {"work_dir": "outputs/netease", 'search_size_per_source': 30},
    "QQMusicClient": {"work_dir": "outputs/qq", 'search_size_per_source': 30},
    "KuwoMusicClient": {"work_dir": "outputs/kuwo", 'search_size_per_source': 30},
    "KugouMusicClient": {"work_dir": "outputs/kugou", 'search_size_per_source': 30}
}

def search_music(keyword, music_sources=DEFAULT_MUSIC_SOURCES):
    music_client = musicdl.MusicClient(music_sources=music_sources,init_music_clients_cfg=INIT_MUSIC_CLIENTS_CFG)
    search_results = music_client.search(keyword=keyword)
    return search_results


if __name__ == "__main__":
    init_music_clients_cfg = {
        "MiguMusicClient": {"work_dir": "migu"},
        "NeteaseMusicClient": {"work_dir": "netease"},
        "QQMusicClient": {"work_dir": "qq"},
        "KuwoMusicClient": {"work_dir": "kuwo"},
        "KugouMusicClient": {"work_dir": "kugou"}
    }
    music_client = musicdl.MusicClient(music_sources=["KugouMusicClient"],init_music_clients_cfg={"KuwoMusicClient": {"work_dir": "outputs/kuwo", 'search_size_per_source': 3}})
    search_results = search_music("七里香", music_sources=["KugouMusicClient"])
    # search_results['KugouMusicClient'][0].download_url
    # (Pdb)dir(search_results['KugouMusicClient'][0])
    # ['album', 'bitrate', 'channels', 'chunk_size', 'codec', 'cover_url', 'default_download_cookies', 'default_download_headers', 'download_url', 'download_url_status', 'downloaded_contents', 'duration', 'duration_s', 'episodes', 'ext', 'fieldnames', 'file_size', 'file_size_bytes', 'fromdict', 'get', 'identifier', 'largerthan', 'legalizepathlength', 'lyric', 'protocol', 'raw_data', 'root_source', 'samplerate', 'save_path', 'singers', 'song_name', 'source', 'todict', 'update', 'with_valid_download_url', 'work_dir']
    import pdb; pdb.set_trace()
    print(json.dumps(search_results.values))
    #music_client.startcmdui()