# python
import os
import yaml

# local
from inpost_availability.logging import setup_logger

logger = setup_logger(__name__)

def load_config(path='config.yaml'):
    logger.info(f'Loading configuration from {path}')
    if not os.path.exists(path):
        logger.error(f'Configuration file not found: {path}')
        return {}
    with open(path, 'r') as f:
        config = yaml.safe_load(f)

    db_uri = os.getenv('MONGO_URI', config['database'].get('uri'))
    db_name = config['database'].get('name', 'inpost')
    collection = config['database'].get('collection', 'locker_availability_fixed')

    return {
        'uri': db_uri,
        'name': db_name,
        'collection': collection,
    }

