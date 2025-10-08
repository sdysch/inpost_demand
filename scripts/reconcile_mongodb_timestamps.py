"""
Comes from a discrepancy where I did not set the timezone correctly on my local machine
and so the timestamps in the MongoDB database are off by 1 hour (github actions uses UTC by default)
this script will go through all the timestamps in the database and correct them by adding
1 hour in cases where timestamp_utc and availability_timestamp are different by 1 hour
"""

from pymongo import MongoClient
from dateutil import parser, tz
from datetime import timezone
from pymongo.errors import BulkWriteError
import sys
import os

MONGO_URI = os.getenv('MONGO_URI')
DB_NAME = 'inpost'
SRC_COLLECTION = 'locker_availability'
TEMP_COLLECTION = 'locker_availability_fixed'
BACKUP_COLLECTION = 'locker_availability_backup'

BATCH_SIZE = 500


def migrate():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    src = db[SRC_COLLECTION]
    temp = db[TEMP_COLLECTION]

    local_tz = tz.gettz('Europe/London')

    total, updated = 0, 0
    batch = []

    print('Starting migration...')
    for doc in src.find({}):
        total += 1
        ts_str = doc.get('availability_timestamp')

        if ts_str:
            try:
                dt = parser.parse(ts_str)
                if dt.tzinfo is None:  # local naive timestamp
                    dt = dt.replace(tzinfo=local_tz).astimezone(timezone.utc)
                    doc['availability_timestamp'] = dt.isoformat()
                    updated += 1
            except Exception as e:
                print(f'Skipping {doc.get("_id")}: {e}')
                continue

        batch.append(doc)

        # insert in batches to avoid memory spikes
        if len(batch) >= BATCH_SIZE:
            try:
                temp.insert_many(batch)
            except BulkWriteError as bwe:
                print(f'Bulk insert error: {bwe.details}')
            batch.clear()

    # insert remaining docs
    if batch:
        temp.insert_many(batch)

    print(f'Done: processed {total}, fixed {updated}')

    # Rename collections safely
    print('Renaming collections...')
    try:
        if BACKUP_COLLECTION in db.list_collection_names():
            db.drop_collection(BACKUP_COLLECTION)
            print('Dropped existing backup collection')

        src.rename(BACKUP_COLLECTION)
        temp.rename(SRC_COLLECTION)
        print(
            f'Migration complete.\n   Backup: {BACKUP_COLLECTION}\n   Active: {SRC_COLLECTION}'
        )

    except Exception as e:
        print(f'Rename failed: {e}')
        sys.exit(1)


if __name__ == '__main__':
    migrate()
