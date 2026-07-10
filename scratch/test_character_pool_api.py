import importlib.util
import json
import sys
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

SERVER_PATH = Path("server.py")
ROOT_DIR = SERVER_PATH.resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def load_server_module():
    spec = importlib.util.spec_from_file_location("character_pool_server_under_test", SERVER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prepare_pool(module, tmp_base):
    module.BASE_DIR = tmp_base
    module.CHARACTER_POOL_DIR = tmp_base / "local_assets" / "characters"
    models_dir = tmp_base / "models"
    models_dir.mkdir(parents=True)
    (models_dir / "mascot.vrm").write_bytes(b"builtin-alicia")
    return module.app.test_client()


def test_character_pool_import_and_list():
    with TemporaryDirectory() as tmp_dir:
        tmp_base = Path(tmp_dir)
        module = load_server_module()
        client = prepare_pool(module, tmp_base)

        legacy_alicia_dir = module.CHARACTER_POOL_DIR / "alicia"
        legacy_alicia_dir.mkdir(parents=True)
        (legacy_alicia_dir / "model.vrm").write_bytes(b"legacy-alicia")
        with open(legacy_alicia_dir / "character.json", "w", encoding="utf-8") as f:
            json.dump({"id": "alicia", "name": "Legacy Alicia", "model": "model.vrm"}, f)

        empty_response = client.get("/api/characters")
        assert empty_response.status_code == 200
        empty_characters = empty_response.get_json()["characters"]
        assert [item["id"] for item in empty_characters] == ["alicia"]
        assert empty_characters[0]["modelUrl"] == "models/mascot.vrm"
        assert empty_characters[0]["sourceType"] == "builtin"
        assert empty_characters[0]["readOnly"] is True

        reserved = client.post(
            "/api/characters/import",
            data={
                "id": "alicia",
                "name": "Duplicate Alicia",
                "author": "tester",
                "sourceUrl": "https://example.test/alicia",
                "license": "test",
                "model": (BytesIO(b"fake-vrm"), "alicia.vrm"),
            },
            content_type="multipart/form-data",
        )
        assert reserved.status_code == 409

        for missing_field in ("author", "sourceUrl", "license"):
            payload = {
                "id": f"missing_{missing_field.lower()}",
                "name": "Invalid Character",
                "author": "tester",
                "sourceUrl": "https://example.test/invalid",
                "license": "test",
                "model": (BytesIO(b"fake-vrm"), "invalid.vrm"),
            }
            payload.pop(missing_field)
            response = client.post(
                "/api/characters/import",
                data=payload,
                content_type="multipart/form-data",
            )
            assert response.status_code == 400

        read_only = client.patch("/api/characters/alicia", json={"name": "Changed"})
        assert read_only.status_code == 409

        response = client.post(
            "/api/characters/import",
            data={
                "id": "sample_001",
                "name": "Sample Character",
                "author": "tester",
                "sourceUrl": "https://example.test/sample",
                "license": "Local test only; redistribution prohibited",
                "allowCommercialUse": "true",
                "model": (BytesIO(b"fake-vrm"), "sample.vrm"),
            },
            content_type="multipart/form-data",
        )
        assert response.status_code == 200
        body = response.get_json()
        assert body["ok"] is True
        assert body["character"]["id"] == "sample_001"
        assert body["character"]["model"] == "model.vrm"
        assert body["character"]["allowCommercialUse"] is True
        assert body["character"]["motionProfile"] == "vrm_humanoid_v1"
        assert body["character"]["status"] == "testing"

        character_dir = module.CHARACTER_POOL_DIR / "sample_001"
        assert (character_dir / "model.vrm").read_bytes() == b"fake-vrm"
        with open(character_dir / "character.json", "r", encoding="utf-8") as f:
            disk_character = json.load(f)
        assert disk_character["name"] == "Sample Character"

        for required_field in ("author", "sourceUrl", "license"):
            for invalid_value in ("   ", None):
                invalid_update = client.patch(
                    "/api/characters/sample_001",
                    json={required_field: invalid_value},
                )
                assert invalid_update.status_code == 400
                with open(character_dir / "character.json", "r", encoding="utf-8") as f:
                    assert json.load(f) == disk_character

        partial_update = client.patch(
            "/api/characters/sample_001",
            json={"name": "Updated Sample"},
        )
        assert partial_update.status_code == 200
        updated_character = partial_update.get_json()["character"]
        assert updated_character["name"] == "Updated Sample"
        for required_field in ("author", "sourceUrl", "license"):
            assert updated_character[required_field] == disk_character[required_field]

        list_response = client.get("/api/characters")
        assert list_response.status_code == 200
        characters = list_response.get_json()["characters"]
        assert [item["id"] for item in characters] == ["alicia", "sample_001"]
        assert characters[1]["sourceType"] == "local"


if __name__ == "__main__":
    print("Running test_character_pool_api.py...")
    test_character_pool_import_and_list()
    print("test_character_pool_api: ok")
