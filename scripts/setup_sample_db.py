import urllib.request
from pathlib import Path

URL = ("https://raw.githubusercontent.com/lerocha/chinook-database/"
       "master/ChinookDatabase/DataSources/Chinook_Sqlite.sqlite")
DEST = Path("data/chinook.db")

DEST.parent.mkdir(exist_ok=True)
urllib.request.urlretrieve(URL, DEST)
print("saved", DEST, DEST.stat().st_size, "bytes")