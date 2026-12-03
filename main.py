import os
import base64
import sys
from typing import Any

from requests import post, get, RequestException
from dotenv import load_dotenv

TOKEN_URL = "https://accounts.spotify.com/api/token"
API_URL = "https://api.spotify.com/v1"
PAGE_SIZE = 50
TIMEOUT = 10  # seconds
FOOTER = "\nLast addition date:\n"
OUTPUT_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "playlist.txt"
)


def load_config() -> tuple[str, str, str]:
    """
    Loads the configuration from the environment (or a .env file).

    :return: client_id, client_secret and id_playlist
    """
    load_dotenv()
    client_id = os.getenv("CLIENT_ID")
    client_secret = os.getenv("CLIENT_SECRET")
    id_playlist = os.getenv("ID_PLAYLIST")
    if not client_id or not client_secret or not id_playlist:
        sys.exit("Missing variables in .env "
                 "(CLIENT_ID, CLIENT_SECRET, ID_PLAYLIST)")
    return client_id, client_secret, id_playlist


def get_token(client_id: str, client_secret: str) -> str:
    """
    Requests an access token using the Client Credentials Flow.

    :param client_id: Spotify app client ID
    :param client_secret: Spotify app client secret
    :return: The token used to make requests to the API.
    """
    auth_bytes = f"{client_id}:{client_secret}".encode("utf-8")
    auth_base64 = base64.b64encode(auth_bytes).decode("utf-8")
    headers = {
        "Authorization": f"Basic {auth_base64}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {"grant_type": "client_credentials"}
    result = post(TOKEN_URL, headers=headers, data=data, timeout=TIMEOUT)
    result.raise_for_status()
    return str(result.json()["access_token"])


def get_auth_header(token: str) -> dict[str, str]:
    """
    Builds the request header.

    :param token: Token used to authenticate the request
    :return: The request header
    """
    return {"Authorization": f"Bearer {token}"}


def get_all_playlist_items(token: str,
                           id_playlist: str) -> list[dict[str, Any]]:
    """
    Fetches all the tracks of a playlist, following the `next` link
    returned by the Spotify API until the last page.

    :param token: Token used to authenticate the request
    :param id_playlist: Playlist ID
    :return: The complete list of fetched tracks
    """
    url: str | None = f"{API_URL}/playlists/{id_playlist}/items"
    params: dict[str, Any] | None = {
        "fields": "next,items(added_at,item(name,artists(name)))",
        "limit": PAGE_SIZE,
    }
    headers = get_auth_header(token)
    all_items: list[dict[str, Any]] = []

    while url:
        result = get(url, headers=headers, params=params, timeout=TIMEOUT)
        result.raise_for_status()
        page = result.json()
        all_items.extend(page.get("items", []))
        url = page.get("next")
        params = None  # `next` already contains every query parameter

    return all_items


def format_track(track: dict[str, Any]) -> str:
    """
    Formats a track as "Artist1, Artist2 — Title".

    :param track: A playlist item returned by the API
    :return: The formatted line, followed by a blank line
    """
    artists = ", ".join(a["name"] for a in track["item"]["artists"])
    return f"{artists} — {track['item']['name']}\n\n"


def json_to_txt(items: list[dict[str, Any]]) -> None:
    """
    Appends to playlist.txt the tracks whose added date is later than the
    last addition date stored in the file, then updates that date.

    :param items: The list of tracks obtained from the API.
    """
    # Local or removed tracks have no `item`
    items = [t for t in items if t.get("item")]
    if not items:
        print("Playlist is empty.")
        return
    latest = max(t["added_at"] for t in items)

    body, last_date = "", ""
    if os.path.isfile(OUTPUT_FILE):
        with open(OUTPUT_FILE, encoding="utf-8") as f:
            content = f.read()
        # Match the footer even without its leading newline (e.g. when the
        # file only contains the footer), otherwise the whole file would be
        # taken as the date and no track would ever be considered new.
        marker = FOOTER.strip("\n")
        if marker in content:
            body, _, last_date = content.rpartition(marker)
            body = body.rstrip("\n")
            body = body + "\n\n" if body else ""
        else:
            body = content
        last_date = last_date.strip()
    else:
        print("Starting first write.")

    new_tracks = sorted(
        (t for t in items if t["added_at"] > last_date),
        key=lambda t: t["added_at"],
    )
    if not new_tracks:
        print("No tracks to add to the file.")
        return

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(body + "".join(map(format_track, new_tracks))
                + FOOTER + latest)
    print("Write complete.")
    print(f"{len(new_tracks)} tracks added.")


def main() -> None:
    client_id, client_secret, id_playlist = load_config()
    try:
        token = get_token(client_id, client_secret)
        print("Request in progress...")
        items = get_all_playlist_items(token, id_playlist)
    except RequestException as e:
        sys.exit(f"Spotify API error: {e}")
    json_to_txt(items)


if __name__ == "__main__":
    main()
