from flask import Blueprint, render_template, request, redirect, url_for, jsonify
import requests
from decouple import config

Online = Blueprint('online', __name__)

TMDB_API_KEY = config("TMDB_API_KEY", None)
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"


def tmdb_search(query):
    """Search TMDB for movies and TV shows."""

    if not TMDB_API_KEY:
        raise ValueError("TMDB API key is not set")

    response = requests.get(
        f"{TMDB_BASE_URL}/search/multi",
        params={
            "api_key": TMDB_API_KEY,
            "query": query,
            "include_adult": False,
            "language": "en-US"
        },
        timeout=10
    )

    response.raise_for_status()
    data = response.json()

    results = []

    for item in data.get("results", []):

        if item.get("media_type") not in ("movie", "tv"):
            continue

        results.append({
            "id": item["id"],
            "name": item.get("title") or item.get("name"),
            "poster": (
                TMDB_IMAGE_URL + item["poster_path"]
                if item.get("poster_path")
                else None
            ),
            "overview": item.get("overview"),
            "release_date": (
                item.get("release_date")
                or item.get("first_air_date")
            ),
            "media_type": item["media_type"]
        })

    return results


@Online.route("/movies/", methods=["GET", "POST"])
def movies():

    if request.method == "POST":

        movie = request.form.get("movie", "").strip()

        if not movie:
            return render_template("movie_search.html")

        return redirect(
            url_for("online.movie_list", movie_name=movie)
        )

    return render_template("movie_search.html")


@Online.route("/movies/<movie_name>/list")
def movie_list(movie_name):

    try:
        results = tmdb_search(movie_name)

    except requests.RequestException as error:
        print("TMDB API error:", error)
        results = []

    return render_template(
        "movie_picker.html",
        movie_name=results
    )


@Online.route("/movies/search/<movie_name>")
def search_movies(movie_name):

    try:
        results = tmdb_search(movie_name)
        return jsonify(results)

    except requests.RequestException as error:
        print("TMDB API error:", error)
        return jsonify({"error": str(error)}), 502


@Online.route("/movies/<movie_name>/", methods=["POST"])
def movie_player(movie_name):

    movie_id = request.form.get("movie_id")
    is_tv = request.form.get("is_tv", "").lower() == "true"

    if not movie_id or not movie_id.isdigit():
        return "Invalid movie ID.", 400

    media_type = "tv" if is_tv else "movie"

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/{media_type}/{movie_id}/external_ids",
            params={"api_key": TMDB_API_KEY},
            timeout=10
        )

        response.raise_for_status()

        imdb_id = response.json().get("imdb_id")

        if not imdb_id:
            return "IMDb ID not available for this title.", 404

        if is_tv:
            vid_url = f"https://vidsrc.mov/embed/tv/{imdb_id}/1/1"
        else:
            vid_url = f"https://vidsrc.mov/embed/movie/{imdb_id}"

        return render_template(
            "movie_player_online.html",
            movie_name=movie_name,
            vid_url=vid_url
        )

    except requests.RequestException as error:
        print("TMDB external ID error:", error)
        return "Could not retrieve movie information.", 502
