import unittest
from unittest import mock

from simpleswap import SimpleSwap
from simpleswap.errors import BaseSimpleSwapException


def fake_response(status_code=200, payload=None):
    import json

    response = mock.Mock(status_code=status_code)
    response.json = lambda object_hook=None: json.loads(json.dumps(payload), object_hook=object_hook)
    return response


class SimpleSwapTests(unittest.TestCase):
    def setUp(self):
        self.client = SimpleSwap("test-key")

    @mock.patch("simpleswap.apis._base.requests.request")
    def test_get_currency_sends_key_symbol_and_timeout(self, request):
        request.return_value = fake_response(payload={"name": "Bitcoin", "symbol": "btc"})

        currency = self.client.currency.get_currency("btc")

        self.assertEqual(currency.name, "Bitcoin")
        method, url = request.call_args.args
        self.assertEqual(method, "GET")
        self.assertEqual(url, "https://api.simpleswap.io/get_currency")
        self.assertEqual(request.call_args.kwargs["params"], {"api_key": "test-key", "symbol": "btc"})
        self.assertEqual(request.call_args.kwargs["timeout"], 30)

    @mock.patch("simpleswap.apis._base.requests.request")
    def test_list_responses_become_objects(self, request):
        request.return_value = fake_response(payload=[{"name": "Bitcoin"}, {"name": "Ethereum"}])

        currencies = self.client.currency.get_all_currencies()

        self.assertEqual([c.name for c in currencies], ["Bitcoin", "Ethereum"])

    @mock.patch("simpleswap.apis._base.requests.request")
    def test_invalid_api_key_raises(self, request):
        request.return_value = fake_response(status_code=401, payload={})

        with self.assertRaises(BaseSimpleSwapException):
            self.client.market.get_market_info()


if __name__ == "__main__":
    unittest.main()
