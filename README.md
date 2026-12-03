# 🎵 Spotify Playlist Tracker

## 📋 Requirements
- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (Python package and project manager)
- A [Spotify for Developers](https://developer.spotify.com/dashboard) account
- Spotify app credentials (`CLIENT_ID`, `CLIENT_SECRET`)
- The target playlist ID
---

## ⚙️ Installation
1. **Clone the repository**
```bash
git clone https://github.com/<your-username>/SpotifyScraper.git
cd SpotifyScraper
```
2. **Install dependencies**
```bash
uv sync
```
> 💡 `uv sync` reads `pyproject.toml` and `uv.lock`, creates a `.venv` virtual environment if needed, and installs the exact locked versions of the dependencies.
3. **Configure environment variables**
Create a `.env` file at the root of the project:
```env
CLIENT_ID=your_spotify_client_id
CLIENT_SECRET=your_spotify_client_secret
ID_PLAYLIST=your_playlist_id
```
> 💡 To get a Spotify playlist ID, right-click the playlist → *Share* → *Copy link to playlist*. The ID is the string between `/playlist/` and `?`.
---

## 🚀 Usage
```bash
uv run main.py
```
On the first run, the `playlist.txt` file is created with all fetched tracks. On subsequent runs, only tracks added since the last sync are appended.
> ✅ The script automatically paginates through the Spotify API (following the `next` link of each page) to fetch the **entire playlist**, regardless of its size — no manual offset configuration needed.
---

## 🔧 Functions
| Function | Description |
|---|---|
| `load_config()` | Loads `CLIENT_ID`, `CLIENT_SECRET` and `ID_PLAYLIST` from the environment / `.env` |
| `get_token(client_id, client_secret)` | Obtains an access token via the Client Credentials Flow |
| `get_auth_header(token)` | Generates the Bearer authorization header |
| `get_all_playlist_items(token, id_playlist)` | Fetches **all** tracks of the playlist by following the API's `next` links |
| `format_track(track)` | Formats a track as `Artist1, Artist2 — Title` |
| `json_to_txt(items)` | Appends new tracks to `playlist.txt` and updates the last addition date |
---

## 📦 Dependencies
Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`.

| Package | Usage |
|---|---|
| `requests` | HTTP requests to the Spotify API |
| `python-dotenv` | Loading environment variables |

To add a new dependency: `uv add <package>`
