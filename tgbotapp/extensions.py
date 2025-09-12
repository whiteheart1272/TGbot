import requests
import json
from config import currency
class APIException(Exception):
    pass
class question:
    @staticmethod
    def get_price(base, quote, amount):
        if base == quote:
            raise APIException('Две одинаковые валюты')
        if not amount.isdigit():
            raise APIException('Amount должен быть числом!')
        if base.capitalize() not in currency:
            raise APIException(f'использование валюты {base} пока недоступно')
        if quote.capitalize() not in currency:
            raise APIException(f'использование валюты {quote} пока недоступно')




        r = requests.get(f'https://api.freecurrencyapi.com/v1/latest?apikey=fca_live_4Za1ZIWzQqlM5wSeSsmIf5c2cmjvZoEx3mN54knc&currencies={currency[quote.capitalize()]}&base_currency={currency[base.capitalize()]}')
        res = json.loads(r.content)["data"][currency[quote.capitalize()]]
        return res * int(amount)