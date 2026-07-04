import pytest
from app.main import app
from app.schemas.common import ResponseModel
from app.schemas.music import MusicInfo, MusicMetadata
from app.api.v1.music import get_music_service


class TestIdentifyMusicAPI:
    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        yield
        app.dependency_overrides.clear()

    async def test_successful_identification(self, mocker, async_client, upload_file):
        mock_service = mocker.AsyncMock()
        music_metadata = {
            "artist": "Mock Artist",
            "title": "Mock Title",
            "score": 95,
            "MUSICBRAINZ_RECORDINGID": "12345",
        }
        response_metadata = MusicMetadata.model_validate(music_metadata)
        mock_service.get_metadata.return_value = ResponseModel(
            code=200, message="Metadata retrieved successfully", data=response_metadata
        )
        app.dependency_overrides[get_music_service] = lambda: mock_service

        response = await async_client.post(
            "/api/v1/music/identify",
            files={"file": (upload_file.filename, upload_file.file, "audio/wav")},
        )

        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["message"] == "Metadata retrieved successfully"
        assert response_data["data"] == music_metadata

    async def test_no_file_uploaded(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        app.dependency_overrides[get_music_service] = lambda: mock_service

        response = await async_client.post("/api/v1/music/identify")

        assert response.status_code == 422

    async def test_invalid_file_format(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        app.dependency_overrides[get_music_service] = lambda: mock_service
        from io import BytesIO

        response = await async_client.post(
            "/api/v1/music/identify",
            files={"file": ("song.txt", BytesIO(b"not music"), "text/plain")},
        )

        assert response.status_code == 400

    async def test_uppercase_extension_accepted(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        music_metadata = {
            "artist": "A",
            "title": "T",
            "score": 90,
            "MUSICBRAINZ_RECORDINGID": "id",
        }
        mock_service.get_metadata.return_value = ResponseModel(
            code=200, message="OK", data=MusicMetadata.model_validate(music_metadata)
        )
        app.dependency_overrides[get_music_service] = lambda: mock_service
        from io import BytesIO

        response = await async_client.post(
            "/api/v1/music/identify",
            files={"file": ("song.MP3", BytesIO(b"data"), "audio/mpeg")},
        )

        assert response.status_code == 200

    async def test_music_not_identified(self, mocker, async_client, upload_file):
        mock_service = mocker.AsyncMock()
        mock_service.get_metadata.return_value = ResponseModel(
            code=404, message="Could not identify the music file.", data=None
        )
        app.dependency_overrides[get_music_service] = lambda: mock_service

        response = await async_client.post(
            "/api/v1/music/identify",
            files={"file": (upload_file.filename, upload_file.file, "audio/wav")},
        )

        assert response.status_code == 404
        assert "could not identify" in response.json()["message"].lower()


class TestSearchMusicAPI:
    @pytest.fixture(autouse=True)
    def setup_and_teardown(self):
        yield
        app.dependency_overrides.clear()

    async def test_successful_search(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        music_info = {
            "cover_url": "http://example.com/cover.jpg",
            "download_url": "http://example.com/download.mp3",
            "duration": "3:30",
            "ext": "mp3",
            "file_size": "5 MB",
            "identifier": "12345",
            "lyric": "Sample lyrics",
            "singers": "Mock Singer",
            "song_name": "Mock Song",
            "source": "Mock Source",
        }
        response_data = [MusicInfo.model_validate(music_info)]
        mock_service.search_music.return_value = ResponseModel(
            code=200,
            message="Search completed successfully",
            data=response_data,
        )
        app.dependency_overrides[get_music_service] = lambda: mock_service

        response = await async_client.get(
            "/api/v1/music/search", params={"keyword": "mock"}
        )

        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["message"] == "Search completed successfully"
        assert response_data["data"] == [music_info]

    async def test_empty_keyword_returns_400(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        app.dependency_overrides[get_music_service] = lambda: mock_service

        response = await async_client.get(
            "/api/v1/music/search", params={"keyword": ""}
        )

        assert response.status_code == 400

    async def test_missing_keyword_param_returns_422(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        app.dependency_overrides[get_music_service] = lambda: mock_service
        response = await async_client.get("/api/v1/music/search")
        assert response.status_code == 422

    async def test_search_empty_result(self, mocker, async_client):
        mock_service = mocker.AsyncMock()
        mock_service.search_music.return_value = ResponseModel(
            code=200, message="Search completed successfully", data=[]
        )
        app.dependency_overrides[get_music_service] = lambda: mock_service

        response = await async_client.get(
            "/api/v1/music/search", params={"keyword": "nonexistent_song_12345"}
        )

        assert response.status_code == 200
        assert response.json()["data"] == []
