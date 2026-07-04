import pytest


class TestGetMetadata:
    def test_returns_correct_dict_structure(self, mocker):
        mock_match = mocker.patch("app.utils.acoustid.acoustid.match")
        mock_match.return_value = [
            (0.98, "recording-id-123", "Test Title", "Test Artist")
        ]
        from app.utils.acoustid import get_metadata
        result = get_metadata("/fake/path.mp3")
        mock_match.assert_called_once_with("N6WLQOXT1O", "/fake/path.mp3")
        assert result == {
            "artist": "Test Artist",
            "title": "Test Title",
            "score": 98,
            "MUSICBRAINZ_RECORDINGID": "recording-id-123",
        }

    def test_returns_none_when_no_match(self, mocker):
        mock_match = mocker.patch("app.utils.acoustid.acoustid.match")
        mock_match.return_value = []
        from app.utils.acoustid import get_metadata
        result = get_metadata("/fake/path.mp3")
        assert result is None

    def test_propagates_acoustid_error(self, mocker):
        import acoustid
        mock_match = mocker.patch("app.utils.acoustid.acoustid.match")
        mock_match.side_effect = acoustid.AcoustidError("API error")
        from app.utils.acoustid import get_metadata
        with pytest.raises(acoustid.AcoustidError):
            get_metadata("/fake/path.mp3")


class TestUpdateMetadata:
    def test_skip_mp3_when_recording_id_exists(self, mocker):
        import mutagen.mp3, mutagen.id3
        mock_mp3 = mocker.MagicMock(spec=mutagen.mp3.MP3)
        mocker.patch("app.utils.acoustid.File", return_value=mock_mp3)
        mock_id3 = mocker.MagicMock(spec=mutagen.id3.ID3)
        mock_id3.__contains__.return_value = True
        mocker.patch("app.utils.acoustid.ID3", return_value=mock_id3)
        mock_get = mocker.patch("app.utils.acoustid.get_metadata")
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.mp3")
        mock_get.assert_not_called()

    def test_update_mp3_when_no_recording_id(self, mocker):
        import mutagen.mp3, mutagen.id3
        mock_mp3 = mocker.MagicMock(spec=mutagen.mp3.MP3)
        mocker.patch("app.utils.acoustid.File", return_value=mock_mp3)
        mock_id3 = mocker.MagicMock(spec=mutagen.id3.ID3)
        mock_id3.__contains__.return_value = False
        mocker.patch("app.utils.acoustid.ID3", return_value=mock_id3)
        mocker.patch(
            "app.utils.acoustid.get_metadata",
            return_value={
                "artist": "Test Artist",
                "title": "Test Title",
                "score": 95,
                "MUSICBRAINZ_RECORDINGID": "rec-123",
            },
        )
        mock_easy = mocker.MagicMock()
        mocker.patch("app.utils.acoustid.EasyID3", return_value=mock_easy)
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.mp3")
        assert mock_easy.__setitem__.call_count >= 2
        mock_easy.save.assert_called_once()

    def test_update_mp3_skipped_when_get_metadata_fails(self, mocker):
        import mutagen.mp3, mutagen.id3
        mock_mp3 = mocker.MagicMock(spec=mutagen.mp3.MP3)
        mocker.patch("app.utils.acoustid.File", return_value=mock_mp3)
        mock_id3 = mocker.MagicMock(spec=mutagen.id3.ID3)
        mock_id3.__contains__.return_value = False
        mocker.patch("app.utils.acoustid.ID3", return_value=mock_id3)
        mocker.patch("app.utils.acoustid.get_metadata", return_value=None)
        mock_easy = mocker.MagicMock()
        mocker.patch("app.utils.acoustid.EasyID3", return_value=mock_easy)
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.mp3")
        mock_easy.save.assert_not_called()

    def test_update_flac_when_no_recording_id(self, mocker):
        import mutagen.flac

        class MockFLAC(mutagen.flac.FLAC):
            _instance = None
            def __new__(cls, *args, **kwargs):
                if cls._instance is not None:
                    return cls._instance
                return super().__new__(cls)
            def __init__(self, *args, **kwargs):
                pass

        mock_audio = mocker.MagicMock(spec=MockFLAC)
        mock_audio.__contains__ = mocker.MagicMock(return_value=False)
        mock_audio.__setitem__ = mocker.MagicMock()
        MockFLAC._instance = mock_audio

        mocker.patch("app.utils.acoustid.File", return_value=mocker.MagicMock(spec=MockFLAC))
        mocker.patch("app.utils.acoustid.FLAC", MockFLAC)
        mocker.patch(
            "app.utils.acoustid.get_metadata",
            return_value={
                "artist": "Artist",
                "title": "Song",
                "score": 90,
                "MUSICBRAINZ_RECORDINGID": "rec-flac",
            },
        )
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.flac")
        mock_audio.__setitem__.assert_any_call("title", "Song")
        mock_audio.__setitem__.assert_any_call("artist", "Artist")
        mock_audio.__setitem__.assert_any_call("MUSICBRAINZ_RECORDINGID", "rec-flac")
        mock_audio.save.assert_called_once()

    def test_skip_flac_when_recording_id_exists(self, mocker):
        import mutagen.flac

        class MockFLAC(mutagen.flac.FLAC):
            _instance = None
            def __new__(cls, *args, **kwargs):
                if cls._instance is not None:
                    return cls._instance
                return super().__new__(cls)
            def __init__(self, *args, **kwargs):
                pass

        mock_audio = mocker.MagicMock(spec=MockFLAC)
        mock_audio.__contains__ = mocker.MagicMock(return_value=True)
        mock_audio.__setitem__ = mocker.MagicMock()
        MockFLAC._instance = mock_audio

        mocker.patch("app.utils.acoustid.File", return_value=mocker.MagicMock(spec=MockFLAC))
        mocker.patch("app.utils.acoustid.FLAC", MockFLAC)
        mock_get = mocker.patch("app.utils.acoustid.get_metadata")
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.flac")
        mock_get.assert_not_called()

    def test_update_ogg_when_no_recording_id(self, mocker):
        import mutagen.oggvorbis

        class MockOgg(mutagen.oggvorbis.OggVorbis):
            _instance = None
            def __new__(cls, *args, **kwargs):
                if cls._instance is not None:
                    return cls._instance
                return super().__new__(cls)
            def __init__(self, *args, **kwargs):
                pass

        mock_audio = mocker.MagicMock(spec=MockOgg)
        mock_audio.__contains__ = mocker.MagicMock(return_value=False)
        mock_audio.__setitem__ = mocker.MagicMock()
        MockOgg._instance = mock_audio

        mocker.patch("app.utils.acoustid.File", return_value=mocker.MagicMock(spec=MockOgg))
        mocker.patch("app.utils.acoustid.OggVorbis", MockOgg)
        mocker.patch(
            "app.utils.acoustid.get_metadata",
            return_value={
                "artist": "Ogg Artist",
                "title": "Ogg Title",
                "score": 85,
                "MUSICBRAINZ_RECORDINGID": "rec-ogg",
            },
        )
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.ogg")
        mock_audio.__setitem__.assert_any_call("title", "Ogg Title")
        mock_audio.__setitem__.assert_any_call("artist", "Ogg Artist")
        mock_audio.__setitem__.assert_any_call("MUSICBRAINZ_RECORDINGID", "rec-ogg")
        mock_audio.save.assert_called_once()

    def test_unsupported_format_skipped(self, mocker):
        mock_file = mocker.patch("app.utils.acoustid.File", return_value=None)
        mock_get = mocker.patch("app.utils.acoustid.get_metadata")
        from app.utils.acoustid import update_metadata
        update_metadata("/fake/path.wma")
        mock_file.assert_called_once_with("/fake/path.wma")
        mock_get.assert_not_called()


class TestSyncMusicMetadata:
    def test_skip_non_audio_files(self, mocker):
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=True)
        mock_update = mocker.patch("app.utils.acoustid.update_metadata")
        mocker.patch("app.utils.acoustid.os.walk", return_value=[
            ("/music", [], ["readme.txt", "cover.jpg", "song.mp3"]),
        ])
        from app.utils.acoustid import sync_music_metadata
        sync_music_metadata("/music")
        mock_update.assert_called_once()
        assert mock_update.call_args[0][0].endswith("song.mp3")

    def test_walk_subdirectories(self, mocker):
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=True)
        mock_update = mocker.patch("app.utils.acoustid.update_metadata")
        mocker.patch("app.utils.acoustid.os.walk", return_value=[
            ("/music", ["sub"], []),
            ("/music/sub", [], ["song.flac", "song.ogg"]),
        ])
        from app.utils.acoustid import sync_music_metadata
        sync_music_metadata("/music")
        assert mock_update.call_count == 2

    def test_collects_failed_files(self, mocker):
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=True)
        mocker.patch("app.utils.acoustid.os.walk", return_value=[
            ("/music", [], ["bad.mp3", "good.flac"]),
        ])
        mock_update = mocker.patch("app.utils.acoustid.update_metadata")
        mock_update.side_effect = [Exception("corrupt file"), None]
        from app.utils.acoustid import sync_music_metadata
        failed = sync_music_metadata("/music")
        assert len(failed) == 1
        assert failed[0]["name"] == "bad"
        assert "corrupt file" in failed[0]["error"]

    def test_returns_empty_list_on_success(self, mocker):
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=True)
        mocker.patch("app.utils.acoustid.os.walk", return_value=[
            ("/music", [], ["song.mp3"]),
        ])
        mocker.patch("app.utils.acoustid.update_metadata", return_value=None)
        from app.utils.acoustid import sync_music_metadata
        failed = sync_music_metadata("/music")
        assert failed == []

    def test_invalid_directory(self, mocker):
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=False)
        from app.utils.acoustid import sync_music_metadata
        result = sync_music_metadata("/nonexistent")
        assert result is None

    def test_handles_mutagen_error(self, mocker):
        import mutagen
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=True)
        mocker.patch("app.utils.acoustid.os.walk", return_value=[
            ("/music", [], ["broken.mp3"]),
        ])
        mocker.patch("app.utils.acoustid.update_metadata",
                     side_effect=mutagen.MutagenError("bad file"))
        from app.utils.acoustid import sync_music_metadata
        failed = sync_music_metadata("/music")
        assert len(failed) == 1
        assert "Mutagen error" in failed[0]["error"]

    def test_handles_acoustid_error(self, mocker):
        import acoustid
        mocker.patch("app.utils.acoustid.os.path.isdir", return_value=True)
        mocker.patch("app.utils.acoustid.os.walk", return_value=[
            ("/music", [], ["unknown.mp3"]),
        ])
        mocker.patch("app.utils.acoustid.update_metadata",
                     side_effect=acoustid.AcoustidError("no match"))
        from app.utils.acoustid import sync_music_metadata
        failed = sync_music_metadata("/music")
        assert len(failed) == 1
        assert "AcoustID error" in failed[0]["error"]
