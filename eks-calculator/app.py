from flask import Flask, request

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def calculator():
    result = None

    if request.method == "POST":
        number1 = float(request.form["number1"])
        number2 = float(request.form["number2"])
        result = number1 + number2

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Add Calculator</title>
        <style>
            body {{
                font-family: Arial;
                text-align: center;
                margin-top: 100px;
            }}

            input {{
                padding: 10px;
                margin: 5px;
                width: 150px;
            }}

            button {{
                padding: 10px 25px;
                cursor: pointer;
            }}

            .result {{
                margin-top: 20px;
                font-size: 24px;
                font-weight: bold;
            }}
        </style>
    </head>

    <body>
        <h1>Add Calculator</h1>

        <form method="POST">
            <input type="number" name="number1"
                   placeholder="Number 1" required>
            <br>

            <input type="number" name="number2"
                   placeholder="Number 2" required>
            <br><br>

            <button type="submit">ADD</button>
        </form>

        <div class="result">
            {f"Result: {result}" if result is not None else ""}
        </div>
    </body>
    </html>
    """

app.run(host="0.0.0.0", port=5000)
