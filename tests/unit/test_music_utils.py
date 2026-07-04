class TestSearchMusic:
    def test_search_music_calls_musicdl(self, mocker):
        mock_client_cls = mocker.patch("app.utils.music.musicdl.MusicClient")
        mock_instance = mock_client_cls.return_value
        mock_instance.search.return_value = {
            "KugouMusicClient": [],
            "NeteaseMusicClient": [],
        }

        from app.utils.music import search_music
        results = search_music("test keyword")

        mock_client_cls.assert_called_once()
        mock_instance.search.assert_called_once_with(keyword="test keyword")
        assert "KugouMusicClient" in results

    def test_search_music_passes_keyword(self, mocker):
        mock_client_cls = mocker.patch("app.utils.music.musicdl.MusicClient")
        mock_instance = mock_client_cls.return_value
        mock_instance.search.return_value = {"MiguMusicClient": []}

        from app.utils.music import search_music
        search_music("七里香")

        mock_instance.search.assert_called_once_with(keyword="七里香")

    def test_search_with_custom_sources(self, mocker):
        mock_client_cls = mocker.patch("app.utils.music.musicdl.MusicClient")
        mock_instance = mock_client_cls.return_value
        mock_instance.search.return_value = {"QQMusicClient": []}

        from app.utils.music import search_music, DEFAULT_MUSIC_SOURCES
        search_music("keyword", music_sources=["QQMusicClient"])

        call_kwargs = mock_client_cls.call_args[1]
        assert "QQMusicClient" in call_kwargs["music_sources"]

    def test_results_contain_multiple_sources(self, mocker):
        mock_client_cls = mocker.patch("app.utils.music.musicdl.MusicClient")
        mock_instance = mock_client_cls.return_value
        mock_instance.search.return_value = {
            "MiguMusicClient": [mocker.MagicMock()],
            "NeteaseMusicClient": [mocker.MagicMock(), mocker.MagicMock()],
        }

        from app.utils.music import search_music
        results = search_music("test")
        assert len(results["MiguMusicClient"]) == 1
        assert len(results["NeteaseMusicClient"]) == 2
