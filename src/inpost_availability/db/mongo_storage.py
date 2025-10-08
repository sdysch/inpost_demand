# python
from datetime import datetime
from pymongo import MongoClient, errors

# local
from inpost_availability.logging import setup_logger
from inpost_availability.config import load_config

logger = setup_logger(__name__)

_client = None
config = load_config()


def get_mongo_client():
    global _client
    if _client is not None:
        return _client

    try:
        client = MongoClient(config['uri'], serverSelectionTimeoutMS=5000)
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

    db = client[config['name']]
    collection = db[config['collection']]

    locker_availability = data['items'][0]['locker_availability']
    details = locker_availability['details']

    doc = {
        'locker_id': locker_id,
        'timestamp_utc': datetime.utcnow(),
        'availability_timestamp': availability_timestamp,
        'status': locker_availability['status'],
        'details_small': details['A'],
        'details_medium': details['B'],
        'details_large': details['C'],
        'raw': data,
    }

    try:
        collection.insert_one(doc)
    except Exception as e:
        logger.error(f'Failed to insert document: {e}')

