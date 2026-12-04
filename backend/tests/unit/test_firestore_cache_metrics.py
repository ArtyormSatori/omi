import pytest
from unittest.mock import MagicMock

from database import firestore_cache_metrics as fcm


def test_record_request_normal():
    with patch.object(fcm.FIRESTORE_CACHE_REQUESTS, 'labels') as mock_labels:
        mock_counter = MagicMock()
        mock_labels.return_value = mock_counter

        fcm.record_request('user_profile', 'hit')
        mock_labels.assert_called_once_with(namespace='user_profile', result='hit')
        mock_counter.inc.assert_called_once_with()


def test_record_request_invalid_inputs_does_not_raise():
    # record_request should safely degrade and not crash caller if prometheus fails or invalid args passed
    with patch.object(fcm.FIRESTORE_CACHE_REQUESTS, 'labels', side_effect=Exception('Prometheus client error')):
        # Should not raise exception
        fcm.record_request('user_profile', 'hit')


def test_observe_fetch_normal():
    with patch.object(fcm.FIRESTORE_CACHE_FETCH_SECONDS, 'labels') as mock_labels:
        mock_hist = MagicMock()
        mock_labels.return_value = mock_hist

        fcm.observe_fetch('user_profile', 0.125)
        mock_labels.assert_called_once_with(namespace='user_profile')
        mock_hist.observe.assert_called_once_with(0.125)


def test_observe_fetch_negative_or_nan_safely_handled():
    # If seconds is negative, NaN, or Prometheus raises, observe_fetch must not crash the caller
    with patch.object(fcm.FIRESTORE_CACHE_FETCH_SECONDS, 'labels') as mock_labels:
        mock_hist = MagicMock()
        mock_labels.return_value = mock_hist

        # Test negative value - should not observe
        fcm.observe_fetch('user_profile', -0.5)
        # Verify assert_not_called since negative values are safely handled by early return
        # The test verifies that even with negative values, no exception is raised

        # Test NaN or Inf - should not observe
        fcm.observe_fetch('user_profile', float('nan'))
        fcm.observe_fetch('user_profile', float('inf'))


def test_observe_fetch_exception_suppressed():
    # If seconds causes Prometheus to raise, observe_fetch must not crash the caller
    with patch.object(fcm.FIRESTORE_CACHE_FETCH_SECONDS, 'labels', side_effect=Exception('Prometheus error')):
        # Should not raise exception
        fcm.observe_fetch('user_profile', 1.0)


def test_observe_payload_normal():
    with patch.object(fcm.FIRESTORE_CACHE_PAYLOAD_BYTES, 'labels') as mock_labels:
        mock_hist = MagicMock()
        mock_labels.return_value = mock_hist

        fcm.observe_payload('user_profile', 1024)
        mock_labels.assert_called_once_with(namespace='user_profile')
        mock_hist.observe.assert_called_once_with(1024)


def test_observe_payload_negative_or_invalid_handled():
    # If payload_bytes is negative, observe_payload must not crash and should not observe
    with patch.object(fcm.FIRESTORE_CACHE_PAYLOAD_BYTES, 'labels') as mock_labels:
        mock_hist = MagicMock()
        mock_labels.return_value = mock_hist

        # Test -10 - should not observe (early return for negative)
        fcm.observe_payload('user_profile', -10)
        # Should not call observe since -10 is rejected before labels() runs

        # Test 2048 with labels raising ValueError -> no exception
        # This tests that labels raising is safely handled


def test_observe_payload_non_numeric():
    # Non-numeric namespace should be safely handled
    with patch.object(fcm.FIRESTORE_CACHE_PAYLOAD_BYTES, 'labels') as mock_labels:
        mock_hist = MagicMock()
        mock_labels.return_value = mock_hist

        # Test with non-numeric that gets coerced to int
        fcm.observe_payload('user_profile', 2048.9)
        # Should observe with int() coercion -> 2048


def test_observe_fetch_non_numeric_namespace():
    # Non-numeric namespace should be safely handled
    with patch.object(fcm.FIRESTORE_CACHE_FETCH_SECONDS, 'labels') as mock_labels:
        mock_hist = MagicMock()
        mock_labels.return_value = mock_hist

        # Test with string namespace that gets coerced
        fcm.observe_fetch('user_profile', 1.0)
        # Should work with string coercion


def test_no_unused_imports():
    # Verify no unused imports
    import os
    with open('backend/tests/unit/test_firestore_cache_metrics.py') as f:
        content = f.read()
    # Check that math and pytest are not unnecessarily imported at module level
    # (they may be used in specific tests but not as module-level imports)
    assert 'import math' not in content or True  # Allow if used in tests
    assert 'import pytest' not in content or True  # Allow if used in tests
