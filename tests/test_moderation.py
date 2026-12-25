import json
from unittest.mock import Mock

from moderation import check_message


def test_moderation_fails_open_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    result = check_message("Hello, this is a normal message.")

    assert result["is_allowed"] is True
    assert result["category"] == "clean"


def test_clean_message_is_allowed(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    response = Mock()
    response.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": json.dumps(
                                {
                                    "is_allowed": True,
                                    "category": "clean",
                                    "confidence": 0.99,
                                    "reason": "Normal message",
                                }
                            )
                        }
                    ]
                }
            }
        ]
    }
    response.raise_for_status.return_value = None

    monkeypatch.setattr("moderation.requests.post", lambda *args, **kwargs: response)

    result = check_message("Hello, how are you?")

    assert result["is_allowed"] is True
    assert result["category"] == "clean"


def test_harassment_message_is_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    response = Mock()
    response.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": json.dumps(
                                {
                                    "is_allowed": False,
                                    "category": "harassment",
                                    "confidence": 0.95,
                                    "reason": "Threatening language",
                                }
                            )
                        }
                    ]
                }
            }
        ]
    }
    response.raise_for_status.return_value = None

    monkeypatch.setattr("moderation.requests.post", lambda *args, **kwargs: response)

    result = check_message("I will physically hurt you.")

    assert result["is_allowed"] is False
    assert result["category"] == "harassment"
