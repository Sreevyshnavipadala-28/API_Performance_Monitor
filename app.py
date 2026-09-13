from flask import Flask, render_template, request, redirect, url_for, jsonify
from database import init_db, get_apis, add_api, delete_api, get_statistics
from monitor import check_api

app = Flask(__name__)

init_db()


@app.route("/")
def index():
    apis = get_apis()
    statistics = get_statistics()
    return render_template(
        "index.html",
        apis=apis,
        statistics=statistics
    )


@app.route("/add", methods=["GET", "POST"])
def add_api_route():
    if request.method == "POST":
        name = request.form["name"]
        url = request.form["url"]

        add_api(name, url)

        return redirect(url_for("index"))

    return render_template("add_api.html")


@app.route("/check/<int:api_id>")
def check_api_route(api_id):
    result = check_api(api_id)
    return jsonify(result)


@app.route("/delete/<int:api_id>")
def delete_api_route(api_id):
    delete_api(api_id)
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return jsonify({
        "status": "running",
        "service": "API Performance Monitor"
    })


if __name__ == "__main__":
    app.run(debug=True)