from flask import Blueprint, render_template, request, url_for, redirect
from PyMovieDb import IMDB
import json
import re


Online = Blueprint('online', __name__)


def _extract_imdb_id(url: str) -> str | None:
    match = re.search(r'tt\d+', url)
    return match.group(0) if match else None


@Online.route("/movies/", methods=["GET", "POST"])
def movies():
    if request.method == "POST":
        movie = request.form.get("movie")
        
        return redirect(url_for("online.movie_list", movie_name=movie))

    return render_template("movie_search.html")


@Online.route("/movies/<movie_name>/list", methods=["GET", "POST"])
def movie_list(movie_name: str):
    imdb = IMDB()
    json_results = json.loads(imdb.search(movie_name, tv=True))

    return render_template("movie_picker.html", movie_name=json_results["results"])


@Online.route("/movies/search/<movie_name>", methods=["GET", "POST"])
def search_movies(movie_name: str):
    imdb = IMDB()
    json_results = json.loads(imdb.search(movie_name, tv=True))

    return json_results


@Online.route("/movies/<movie_name>/", methods=["GET", "POST"])
def movie_player(movie_name:str):
    id = _extract_imdb_id(request.form.get('movie_name'))
    
    print(request.form.get('is_tv'))
    if request.form.get('is_tv', '').lower() == 'true':
        return render_template("movie_player_online.html", movie_name=movie_name, vid_url="https://vidsrc.mov/embed/tv/" + id + "/1/1")
    
    return render_template("movie_player_online.html", movie_name=movie_name, vid_url="https://vidsrc.mov/embed/movie/" + id)