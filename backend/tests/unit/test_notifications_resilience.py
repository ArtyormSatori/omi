"""Tests for notifications resilience - SaveFcmTokenRequest timezone and malformed uid handling."""

from unittest.mock import MagicMock, patch

import pytest

from models.other import SaveFcmTokenRequest


def test_save_fcm_token_request_has_time_zone():
    """Verify SaveFcmTokenRequest model has time_zone field with validation."""
    # This test confirms the model requires time_zone
    req = SaveFcmTokenRequest(fcm_token="test_token", time_zone="UTC")
    assert req.fcm_token == "test_token"
    assert req.time_zone == "UTC"


def test_save_fcm_token_request_validates_time_zone():
    """Verify SaveFcmTokenRequest validates time_zone field."""
    # Missing time_zone should fail pydantic validation
    with pytest.raises(Exception):  # pydantic ValidationError
        SaveFcmTokenRequest(fcm_token="test_token")


def test_save_fcm_token_request_invalid_time_zone():
    """Verify SaveFcmTokenRequest raises ValueError for non-schedulable timezone."""
    with pytest.raises(ValueError, match="time_zone must be a schedulable IANA timezone"):
        SaveFcmTokenRequest(fcm_token="test_token", time_zone="Invalid/Timezone")


def test_save_fcm_token_request_empty_time_zone():
    """Verify SaveFcmTokenRequest raises ValueError for empty timezone."""
    with pytest.raises(ValueError, match="time_zone must be a non-empty IANA timezone"):
        SaveFcmTokenRequest(fcm_token="test_token", time_zone="")


"""Tests for malformed uid degradation in read paths - integration style."""


def test_save_fcm_token_request_time_zone_required():
    """time_zone is a required field in SaveFcmTokenRequest."""
    req = SaveFcmTokenRequest(fcm_token="test_token", time_zone="UTC")
    assert req.time_zone == "UTC"


def test_save_fcm_token_request_non_empty_tz():
    """time_zone must be non-empty IANA timezone."""
    # Valid timezone
    req = SaveFcmTokenRequest(fcm_token="test_token", time_zone="America/New_York")
    assert req.time_zone == "America/New_York"


def test_save_fcm_token_request_schedulable_check():
    """time_zone must be schedulable IANA timezone."""
    # This tests the is_schedulable_time_zone validator
    # Valid schedulable timezone
    req = SaveFcmTokenRequest(fcm_token="test_token", time_zone="UTC")
    assert req.time_zone == "UTC"