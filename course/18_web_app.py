"""Lesson 18 - A web app with Flask. Run with --serve, then open http://127.0.0.1:5000"""
import sys

from flask import Flask, request

app = Flask(__name__)


@app.get("/")
def page():
    grams = request.args.get("grams", default=25.0, type=float)
    return f"<h1>{grams / 1000 * 20:.2f}</h1><p>Cost of {grams:g} g at 20 per kg</p>"


if __name__ == "__main__":
    if "--serve" in sys.argv:
        app.run(host="127.0.0.1", port=5000)       # 127.0.0.1: only this device can connect
    else:
        reply = app.test_client().get("/?grams=50")          # test without starting a server
        print(reply.status_code, reply.text)
