from flask import Blueprint, render_template, request, url_for, redirect
from PyMovieDb import IMDB
import json
import re


Online = Blueprint('online', __name__)


def _extract_imdb_id(url: str) -> str | None:
    match = re.search(r'tt\d+', url)
    return match.group(0) if match else None


@Online.route("/media/", methods=["GET", "POST"])
def medias():
    if request.method == "POST":
        media = request.form.get("media")
        
        return redirect(url_for("online.media_list", media_name=media))

    return render_template("media_search.html")


@Online.route("/medias/<media_name>/list", methods=["GET", "POST"])
def media_list(media_name: str):
    imdb = IMDB()
    json_results = json.loads(imdb.search(media_name, tv=True))

    return render_template("media_picker.html", media_name=json_results["results"])


@Online.route("/medias/search/<media_name>", methods=["GET", "POST"])
def search_medias(media_name: str):
    imdb = IMDB()
    json_results = json.loads(imdb.search(media_name, tv=True))

    return json_results


@Online.route("/medias/<media_name>/", methods=["GET", "POST"])
def media_player(media_name:str):
    id = _extract_imdb_id(request.form.get('media_name'))
    
    print(request.form.get('is_tv'))
    if request.form.get('is_tv', '').lower() == 'true':
        return render_template("media_player_online.html", media_name=media_name, vid_url="https://vidsrc.mov/embed/tv/" + id + "/1/1")
    
    return render_template("media_player_online.html", media_name=media_name, vid_url="https://vidsrc.mov/embed/movie/" + id)