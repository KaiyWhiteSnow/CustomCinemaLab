import os

from flask import Blueprint, redirect, render_template, url_for, request
import json
from rapidfuzz import fuzz


Offline = Blueprint('offline', __name__)


def _get_media_by_name(media_name: str):
    """_summary_

    Args:
        media_name (str): Query param

    Returns:
        _String_: filename of media if one is found
    """
    data = json.loads(open("app/static/media/media_list.json").read())
    curr_highest = 0
    curr_highest_name = None
            
    for media in data['medias']:
        if fuzz.WRatio(media['media_name'], media_name) > curr_highest:
            curr_highest = fuzz.WRatio(media['media_name'], media_name)
            curr_highest_name = media['file_name']
        
    return curr_highest_name


def _delete_old_medias():
    """_summary_

    Returns:
        _type_: _description_
    """
    data = json.loads(open("app/static/media/media_list.json").read())
    
    for media in data['medias']:
        if not os.path.exists(f"app/static/media/{media['file_name']}"):
            data['medias'].remove(media)
    
    with open("app/static/media/media_list.json", "w") as f:
        json.dump(data, f, indent=4)


def _update_media_list():
    """_summary_

    Returns:
        _type_: _description_
    """
    data = json.loads(open("app/static/media/media_list.json").read())
    data['medias'] = []
    
    for media in os.listdir("app/static/media/"):
        if media.endswith(".mp4"):
            data['medias'].append({
                "media_name": media.replace(".mp4", ""),
                "file_name": media
            })
    
    with open("app/static/media/media_list.json", "w") as f:
        json.dump(data, f, indent=4)


@Offline.before_request
def before_first_request():
    _delete_old_medias()
    _update_media_list()


@Offline.route("/force_update/", methods=["GET", "POST"])
def force_update():
    _delete_old_medias()
    _update_media_list()
    return redirect(url_for("offline.medias"))


@Offline.route("/medias/", methods=["GET", "POST"])
def medias():
    if request.method == 'POST':
        
        if request.form.get('media'):
            file_name = _get_media_by_name(request.form.get('media'))
            
            return redirect(url_for("offline.media", media_name=file_name))
        
    return render_template("media_search.html")


@Offline.route("/medias/<media_name>/", methods=["GET", "POST"])
def media(media_name:str):
    return render_template("media_player_offline.html", media_name=media_name)