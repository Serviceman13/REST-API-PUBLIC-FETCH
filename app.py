from flask import Flask, jsonify, request
import httpx

app = Flask(__name__)
# GET endpoint that fetches data from a remote API


@app.route("/items", methods=["GET"])
async def get_items():
    url = "https://vpic.nhtsa.dot.gov/api/vehicles/GetVehicleVariableList?format=json"

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, timeout=5)

        resp.raise_for_status()
        data = resp.json()

        filtered = [
            item
            for item in data["Results"]
            if item["GroupName"] == "Active Safety System"
        ]

        return jsonify(filtered), 200

    except httpx.HTTPStatusError as http_err:
        return jsonify({"error": str(http_err)}), resp.status_code

    except httpx.RequestError as err:
        return jsonify({"error": str(err)}), 503


if __name__ == "__main__":
    app.run(debug=True, port=5000)
