from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import main


TEST_API_KEY = "test-api-key"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main, "VALID_API_KEY", TEST_API_KEY)

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    test_session = sessionmaker(autoflush=False, autocommit=False, bind=engine)
    monkeypatch.setattr(main, "SessionLocal", test_session)
    main.Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[main.get_db] = override_get_db
    with TestClient(main.app) as test_client:
        yield test_client

    main.app.dependency_overrides.pop(main.get_db, None)
    main.Base.metadata.drop_all(bind=engine)
    engine.dispose()


def add_history_records(count: int) -> list[int]:
    records = [
        main.ScrapeHistory(
            url=f"https://example-{index}.com",
            title=f"Example {index}",
            links_count=index,
            images_count=0,
            created_at=datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=index),
        )
        for index in range(count)
    ]
    with main.SessionLocal() as db:
        db.add_all(records)
        db.commit()
        return [record.id for record in records]


def test_history_pagination_returns_only_requested_page(client):
    ids = add_history_records(3)

    response = client.get(
        "/history?page=2&limit=2",
        headers={"x-api-key": TEST_API_KEY},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["total"] == 3
    assert payload["count"] == 1
    assert payload["page"] == 2
    assert payload["limit"] == 2
    assert [row["id"] for row in payload["data"]] == [ids[0]]


def test_history_entry_returns_existing_record_and_404_for_missing_id(client):
    record_id = add_history_records(1)[0]
    headers = {"x-api-key": TEST_API_KEY}

    response = client.get(f"/history/{record_id}", headers=headers)
    missing_response = client.get("/history/9999", headers=headers)

    assert response.status_code == 200
    assert response.json()["title"] == "Example 0"
    assert missing_response.status_code == 404


@pytest.mark.parametrize("headers", [{}, {"x-api-key": "wrong-key"}])
def test_history_requires_valid_api_key(client, headers):
    response = client.get("/history", headers=headers)

    assert response.status_code == 401


@pytest.mark.parametrize(
    ("url", "expected_status"),
    [
        ("not-a-valid-url", 422),
        ("http://127.0.0.1", 400),
        ("http://192.168.1.1", 400),
        ("https://user:password@example.com", 400),
    ],
)
def test_scrape_rejects_invalid_or_unsafe_urls(client, url, expected_status):
    response = client.post(
        "/scrape",
        headers={"x-api-key": TEST_API_KEY},
        json={"url": url},
    )

    assert response.status_code == expected_status
