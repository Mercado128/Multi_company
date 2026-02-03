from flask import Blueprint, render_template

bp = Blueprint("web", __name__)


@bp.get("/")
def index():
    # Page UI locale
    return render_template("index.html")
