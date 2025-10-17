# python
import pandas as pd
from pymongo import MongoClient
import os
import sys

# local
from inpost_availability.logging import setup_logger

logger = setup_logger(__name__)

MONGO_URI = os.getenv('MONGO_URI')
DB_NAME = 'inpost'
COLLECTION = 'locker_availability_fixed'


def main(args):
    assert args.output.endswith('.csv') or args.output.endswith(
        '.parquet'
    ), 'Output file must be .csv or .parquet'

    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION]

    excludes = {'raw': 0, '_id': 0}

    try:
        with open(args.output, 'w', encoding='utf-8') as f:
            cursor = collection.find({}, excludes)
            df = pd.DataFrame(list(cursor))
            if args.output.endswith('.csv'):
                df.to_csv(f, index=False)
            else:
                df.to_parquet(f, index=False)

        logger.info(f'Data successfully written to {args.output}')
    except Exception as e:
        logger.error(f'Error writing data: {e}')


if __name__ == '__main__':
    from argparse import ArgumentParser

    parser = ArgumentParser()

    parser.add_argument('--output', required=True, help='Output file path')

    args = parser.parse_args()
    main(args)
