import time

import redis

from tests.functional.settings import test_settings

if __name__ == '__main__':
    redis_client = redis.Redis(host=f'{test_settings.REDIS_IP}', port=6379, db=0)

    while True:
        try:
            if redis_client.ping():
                print("Redis is up and running!")
                break
        except redis.exceptions.ConnectionError as e:
            print(f"Redis is not yet available. Error: {e}")

        time.sleep(1)