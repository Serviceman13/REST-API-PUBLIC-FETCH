from flask import Flask, jsonify, request, render_template_string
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


# Frontend webpage


@app.route("/")
def home():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Active Safety Systems</title>
    </head>
    <body>
        <h1>Active Safety Systems</h1>
        <p id="status">Loading data...</p>

        <table border="1" cellpadding="8">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Group Name</th>
                </tr>
            </thead>
            <tbody id="results"></tbody>
        </table>
<script>
    async function loadItems() {
        try {
            const response = await fetch("/items");

            if (!response.ok) {
                throw new Error("Unable to retrieve data.");
            }

            const data = await response.json();
            const table = document.getElementById("results");

            data.forEach(item => {
                const row = table.insertRow();
                row.insertCell().textContent = item.ID;
                row.insertCell().textContent = item.Name;
                row.insertCell().textContent = item.GroupName;
            });

            document.getElementById("status").textContent =
                data.length + " records found.";

        } catch (error) {
            document.getElementById("status").textContent =
                "Error loading data. Please try again.";
        }
    }

    loadItems();
</script>
    </body>
    </html>
    """)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
