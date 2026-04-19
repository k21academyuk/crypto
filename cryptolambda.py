import json
import urllib3

http = urllib3.PoolManager()

def lambda_handler(event, context):
    print("DEBUG Event:", json.dumps(event))

    action_group = event.get("actionGroup")
    function_name = event.get("function")

    # Parameters arrive as a list of {name, type, value}
    params_list = event.get("parameters", []) or []
    params = {p.get("name"): p.get("value")
              for p in params_list if isinstance(p, dict)}

    coin = (params.get("coin") or "bitcoin").lower()
    currency = (params.get("currency") or "usd").lower()

    try:
        url = ("https://api.coingecko.com/api/v3/simple/price"
               f"?ids={coin}&vs_currencies={currency}")
        resp = http.request("GET", url, timeout=5.0)

        if resp.status != 200:
            text = (f"The price service is temporarily unavailable "
                    f"(status {resp.status}). Please try again shortly.")
        else:
            data = json.loads(resp.data.decode("utf-8"))
            price = data.get(coin, {}).get(currency)
            if price is None:
                text = (f"Sorry, I couldn't find a price for '{coin}' "
                        f"in {currency.upper()}. Please check the coin "
                        f"name (e.g., bitcoin, ethereum, solana).")
            else:
                text = (f"The current price of {coin.capitalize()} "
                        f"in {currency.upper()} is {price}.")
    except Exception as e:
        text = f"Error while fetching price: {str(e)}"

    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup": action_group,
            "function": function_name,
            "functionResponse": {
                "responseBody": {
                    "TEXT": {
                        "body": text
                    }
                }
            }
        },
        "sessionAttributes": event.get("sessionAttributes", {}),
        "promptSessionAttributes": event.get("promptSessionAttributes", {})
    }
