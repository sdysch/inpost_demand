import argparse
import requests
from datetime import datetime

# local imports
from inpost_availability.api.endpoints import POINTS
from inpost_availability.logging import setup_logger

logger = setup_logger(__name__)


def poll_locker(locker_name: str):
    url = f'{POINTS}?name={locker_name}'
    logger.info(f'Polling locker...')

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        logger.info(f'Successfully fetched data')
    except requests.RequestException as e:
        logger.error(f'Error fetching data: {e}')

    return data


def main(args):

    # get data
    data = poll_locker(args.locker_id)
    availability_timestamp = datetime.now().isoformat()

    # store data
    logger.info(f'Storing data to MongoDB')
    from inpost_availability.db.mongo_storage import insert_availability
    insert_availability(data, args.locker_id, availability_timestamp)
    logger.info(f'Done')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Poll InPost locker availability.')

    parser.add_argument(
        '-i', '--locker-id',
        required=True,
        help='Locker ID to poll'
    )

    args = parser.parse_args()

    main(args)
