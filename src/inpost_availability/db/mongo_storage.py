# python
import os
from datetime import datetime
from pymongo import MongoClient, errors

# local
from inpost_availability.logging import setup_logger

MONGO_URI = os.getenv('MONGO_URI')
DB_NAME = 'inpost'
COLLECTION_NAME = 'locker_availability_fixed'

_client = None

logger = setup_logger(__name__)


def get_mongo_client():
    global _client
    if _client is not None:
        return _client

    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        # Ping to verify connection
        client.admin.command('ping')
        logger.info('MongoDB connection successful.')
        _client = client
        return client
    except errors.ServerSelectionTimeoutError as e:
        logger.error(f'MongoDB connection failed: {e}')
        return None


def insert_availability(data: dict, locker_id: str, availability_timestamp: str):
    client = get_mongo_client()
    if client is None:
        logger.warning('Skipping insert — no MongoDB connection.')
        return

    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    locker_availability = data['items'][0]['locker_availability']
    status = locker_availability['status']
    details = locker_availability['details']
    details_small, details_medium, details_large = (
        details['A'],
        details['B'],
        details['C'],
    )

    doc = {
        'locker_id': locker_id,
        'timestamp_utc': datetime.utcnow(),
        'availability_timestamp': availability_timestamp,
        'status': status,
        'details_small': details_small,
        'details_medium': details_medium,
        'details_large': details_large,
        'raw': data,
    }

    try:
        collection.insert_one(doc)
    except Exception as e:
        logger.error(f'Failed to insert document: {e}')
