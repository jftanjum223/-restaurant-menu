from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json

DATABASE_FILE = "database.json"


def load_database():
    with open(DATABASE_FILE, "r") as file:
        return json.load(file)


def save_database(data):
    with open(DATABASE_FILE, "w") as file:
        json.dump(data, file, indent=4)


class StudentAPI(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        response = json.dumps(data).encode()

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()

        self.wfile.write(response)

    def read_json_body(self):
        content_length = int(
            self.headers.get("Content-Length", 0)
        )

        body = self.rfile.read(content_length)

        return json.loads(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        database = load_database()
        foods = database["foods"]

        if path == "/api/food":

            category = params.get(
                "category", [None]
            )[0]

            available = params.get(
                "available", [None]
            )[0]

            if category:
                foods = [
                    food
                    for food in foods
                    if food["category"] == category
                ]

            if available:
                foods = [
                    food
                    for food in foods
                    if food["available"] == int(available)
                ]

            self.send_json(
                200,
                {
                    "success": True,
                    "data": foods
                }
            )

            return

        parts = path.split("/")

        if (
            len(parts) == 4
            and parts[1] == "api"
            and parts[2] == "foods"
        ):

            try:
                food_id: int = int(parts[3])

            except ValueError:
                self.send_json(
                    400,
                    {
                        "success": False,
                        "error": "Invalid food ID"
                    }
                )

                return

            for food in foods:

                if food["id"] == food_id:

                    self.send_json(
                        200,
                        {
                            "success": True,
                            "data": food
                        }
                    )

                    return

            self.send_json(
                404,
                {
                    "success": False,
                    "error": "Food not found"
                }
            )

            return

        self.send_json(
            404,
            {
                "success": False,
                "error": "Endpoint not found"
            }
        )

    def do_POST(self):

        if self.path != "/api/foods":

            self.send_json(
                404,
                {
                    "success": False,
                    "error": "Endpoint not found"
                }
            )

            return

        try:

            data = self.read_json_body()

            database = load_database()
            foods = database["foods"]

            new_id = (
                max(food["id"] for food in foods) + 1
                if foods
                else 1
            )

            food = {
                "id": new_id,
                "name": data["name"],
                "category": data["category"],
                "price": data["price"],
                "available": data["available"]
            }

            foods.append(food)

            save_database(database)

            self.send_json(
                201,
                {
                    "success": True,
                    "message": "Food created successfully",
                    "data": food
                }
            )

        except Exception as e:

            self.send_json(
                400,
                {
                    "success": False,
                    "error": str(e)
                }
            )

    def do_PUT(self):

        parts = self.path.split("/")

        if len(parts) != 4:

            self.send_json(
                404,
                {
                    "success": False,
                    "error": "Invalid endpoint"
                }
            )

            return

        try:

            food_id = int(parts[3])

            data = self.read_json_body()

            database = load_database()
            foods = database["foods"]

            for food in foods:

                if food["id"] == food_id:

                    food["name"] = data["name"]
                    food["category"] = data["category"]
                    food["price"] = data["price"]
                    food["available"] = data["available"]

                    save_database(database)

                    self.send_json(
                        200,
                        {
                            "success": True,
                            "message": "Food updated successfully",
                            "data": food
                        }
                    )

                    return

            self.send_json(
                404,
                {
                    "success": False,
                    "error": "Food not found"
                }
            )

        except Exception as e:

            self.send_json(
                400,
                {
                    "success": False,
                    "error": str(e)
                }
            )

    def do_DELETE(self):

        parts = self.path.split("/")

        if len(parts) != 4:

            self.send_json(
                404,
                {
                    "success": False,
                    "error": "Invalid endpoint"
                }
            )

            return

        try:

            food_id = int(parts[3])

            database = load_database()
            foods = database["foods"]

            for food in foods:

                if food["id"] == food_id:

                    foods.remove(food)

                    save_database(database)

                    self.send_json(
                        200,
                        {
                            "success": True,
                            "message": "Food deleted successfully"
                        }
                    )

                    return

            self.send_json(
                404,
                {
                    "success": False,
                    "error": "Food not found"
                }
            )

        except Exception as e:

            self.send_json(
                400,
                {
                    "success": False,
                    "error": str(e)
                }
            )


server = HTTPServer(
    ("", 5000),
    FoodAPI
)

print("Food API running on port 5000...")

server.serve_forever()

