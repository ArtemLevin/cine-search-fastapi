https://github.com/ArtemLevin/Async_API_sprint_1.git


При тестировании из **docker-compose** необходимо в tests/functional/settings.py переменным задать значения, указанные ниже:

- APP_IP = 'app'
- REDIS_IP = 'elasticsearch'
- ELASTIC_IP = 'redis'

При **локальном** тестировании необходимо в tests/functional/settings.py переменным задать значения, указанные ниже:

- APP_IP = '0.0.0.0'
- REDIS_IP = 'localhost'
- ELASTIC_IP = 'localhost'

Пишу проект фактически один, поэтому покрыть тестами **/genres** не хватило времени.
.env оставил для облегчения тестирования.
