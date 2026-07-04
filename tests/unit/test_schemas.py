import pytest
from app.schemas.common import ResponseModel
from app.schemas.music import MusicMetadata, MusicInfo


class TestResponseModel:
    def test_success_with_data(self):
        model = ResponseModel.success(data={"key": "value"}, message="ok")
        assert model.code == 200
        assert model.message == "ok"
        assert model.data == {"key": "value"}

    def test_success_without_message(self):
        model = ResponseModel.success(data=[1, 2, 3])
        assert model.code == 200
        assert model.message is None
        assert model.data == [1, 2, 3]

    def test_success_with_none_data(self):
        model = ResponseModel.success(data=None)
        assert model.code == 200
        assert model.data is None

    def test_generic_response_differs_from_success(self):
        model = ResponseModel(code=400, message="bad request", data=None)
        assert model.code == 400


class TestMusicMetadata:
    def test_valid_metadata(self):
        data = {
            "artist": "周杰伦",
            "title": "七里香",
            "score": 98,
            "MUSICBRAINZ_RECORDINGID": "abc12345-1234-1234-1234-abc12345",
        }
        meta = MusicMetadata.model_validate(data)
        assert meta.artist == "周杰伦"
        assert meta.title == "七里香"
        assert meta.score == 98
        assert meta.MUSICBRAINZ_RECORDINGID == "abc12345-1234-1234-1234-abc12345"

    def test_missing_required_field(self):
        data = {"artist": "test", "title": "test", "score": 50}
        with pytest.raises(Exception):
            MusicMetadata.model_validate(data)

    def test_extra_field_ignored_by_default(self):
        data = {
            "artist": "test",
            "title": "test",
            "score": 80,
            "MUSICBRAINZ_RECORDINGID": "id-123",
            "extra_field": "should be ignored",
        }
        meta = MusicMetadata.model_validate(data)
        assert not hasattr(meta, "extra_field")

    def test_zero_score(self):
        data = {
            "artist": "unknown",
            "title": "unknown",
            "score": 0,
            "MUSICBRAINZ_RECORDINGID": "id-000",
        }
        meta = MusicMetadata.model_validate(data)
        assert meta.score == 0


class TestMusicInfo:
    def test_valid_music_info(self):
        data = {
            "cover_url": "http://example.com/cover.jpg",
            "download_url": "http://example.com/song.mp3",
            "duration": "4:30",
            "ext": "flac",
            "file_size": "12345678",
            "identifier": "song_001",
            "lyric": "lyrics here",
            "singers": "Singer Name",
            "song_name": "Song Title",
            "source": "NeteaseMusicClient",
        }
        info = MusicInfo.model_validate(data)
        assert info.cover_url == "http://example.com/cover.jpg"
        assert info.download_url == "http://example.com/song.mp3"
        assert info.duration == "4:30"
        assert info.ext == "flac"
        assert info.file_size == "12345678"
        assert info.identifier == "song_001"
        assert info.lyric == "lyrics here"
        assert info.singers == "Singer Name"
        assert info.song_name == "Song Title"
        assert info.source == "NeteaseMusicClient"

    def test_extra_field_ignored(self):
        data = {
            "cover_url": "http://example.com/c.jpg",
            "download_url": "http://example.com/d.mp3",
            "duration": "3:00",
            "ext": "mp3",
            "file_size": "5000",
            "identifier": "id",
            "lyric": "",
            "singers": "S",
            "song_name": "N",
            "source": "QQMusicClient",
            "unknown_field": "should not appear",
            "bitrate": 320,
        }
        info = MusicInfo.model_validate(data)
        assert not hasattr(info, "unknown_field")
        assert not hasattr(info, "bitrate")

    def test_empty_fields(self):
        data = {
            "cover_url": "",
            "download_url": "",
            "duration": "",
            "ext": "",
            "file_size": "",
            "identifier": "",
            "lyric": "",
            "singers": "",
            "song_name": "",
            "source": "",
        }
        info = MusicInfo.model_validate(data)
        assert info.cover_url == ""
