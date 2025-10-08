import pytest
from unittest.mock import patch, MagicMock
from pymongo.errors import ServerSelectionTimeoutError
from datetime import datetime

from inpost_availability.db.mongo_storage import get_mongo_client, insert_availability


def test_get_mongo_client_success():
    mock_client = MagicMock()
    mock_client.admin.command.return_value = {"ok": 1}

    with patch('inpost_availability.db.mongo_storage.MongoClient', return_value=mock_client):
        client = get_mongo_client()
        assert client is mock_client
        mock_client.admin.command.assert_called_once_with('ping')


sample_data = {
    'items': [
        {
            'locker_availability': {
                'status': 'open',
                'details': {
                    'A': 'VERY_LOW',
                    'B': 'LOW',
                    'C': 'NORMAL'
                }
            }
        }
    ]
}


def test_insert_availability_success():
    mock_collection = MagicMock()
    mock_db = MagicMock()
    mock_client = MagicMock()

    mock_db.__getitem__.return_value = mock_collection
    mock_client.__getitem__.return_value = mock_db

    with patch('inpost_availability.db.mongo_storage.get_mongo_client', return_value=mock_client):
        insert_availability(sample_data, locker_id='UK123', availability_timestamp='2025-10-08T12:00Z')
        assert mock_collection.insert_one.call_count == 1
        inserted_doc = mock_collection.insert_one.call_args[0][0]
        assert inserted_doc['locker_id'] == 'UK123'
        assert inserted_doc['status'] == 'open'
        assert inserted_doc['details_small'] == 'VERY_LOW'
        assert inserted_doc['details_medium'] == 'LOW'
        assert inserted_doc['details_large'] == 'NORMAL'
        assert inserted_doc['availability_timestamp'] == '2025-10-08T12:00Z'
        assert inserted_doc['raw'] == sample_data
        assert isinstance(inserted_doc['timestamp_utc'], datetime)

