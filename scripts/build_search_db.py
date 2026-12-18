import os
import re
import sqlite3
import sys
import unicodedata
import osmium


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class SearchDBHandler(osmium.SimpleHandler):
    def __init__(self, conn: sqlite3.Connection):
        super().__init__()
        self.conn = conn
        self.cur = conn.cursor()
        self.batch = []
        self.batch_size = 5000

    def _flush(self):
        if not self.batch:
            return
        self.cur.executemany(
            """
            INSERT INTO streets (name, name_norm, city, city_norm, lat, lon, kind)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            self.batch,
        )
        self.batch.clear()

    def node(self, n):
        tags = n.tags
        if "addr:street" in tags and "addr:housenumber" in tags and n.location.valid():
            street = tags.get("addr:street", "")
            number = tags.get("addr:housenumber", "")
            city = tags.get("addr:city") or tags.get("addr:suburb") or ""
            full_name = f"{street} {number}".strip()
            self.batch.append(
                (
                    full_name,
                    normalize_text(full_name),
                    city,
                    normalize_text(city),
                    n.location.lat,
                    n.location.lon,
                    "address",
                )
            )
            if len(self.batch) >= self.batch_size:
                self._flush()

    def way(self, w):
        tags = w.tags
        if "highway" in tags and "name" in tags:
            name = tags.get("name", "")
            if not name:
                return
            city = tags.get("addr:city") or tags.get("is_in:city") or ""
            lats, lons = [], []
            for nd in w.nodes:
                if nd.location.valid():
                    lats.append(nd.location.lat)
                    lons.append(nd.location.lon)
            if not lats:
                return
            mid_lat = sum(lats) / len(lats)
            mid_lon = sum(lons) / len(lons)
            self.batch.append(
                (
                    name,
                    normalize_text(name),
                    city,
                    normalize_text(city),
                    mid_lat,
                    mid_lon,
                    "street",
                )
            )
            if len(self.batch) >= self.batch_size:
                self._flush()

    def finalize(self):
        self._flush()
        self.conn.commit()


def main():
    if len(sys.argv) != 3:
        print("Uso: python build_search_db.py <input.osm.pbf> <output.db>")
        sys.exit(1)

    pbf_path, db_path = sys.argv[1], sys.argv[2]
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = OFF;")
    cur.execute("PRAGMA synchronous = OFF;")

    cur.execute(
        """
        CREATE TABLE streets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            name_norm TEXT NOT NULL,
            city TEXT,
            city_norm TEXT,
            lat REAL NOT NULL,
            lon REAL NOT NULL,
            kind TEXT NOT NULL
        );
        """
    )

    print(f"Procesando {pbf_path}...")
    handler = SearchDBHandler(conn)
    handler.apply_file(pbf_path, locations=True)
    handler.finalize()

    print("Creando índice FTS5...")
    cur.execute(
        """
        CREATE VIRTUAL TABLE streets_fts USING fts5(
            name_norm,
            city_norm,
            content='streets',
            content_rowid='id'
        );
        """
    )
    cur.execute(
        """
        INSERT INTO streets_fts(rowid, name_norm, city_norm)
        SELECT id, name_norm, city_norm FROM streets;
        """
    )
    conn.commit()
    cur.execute("VACUUM;")
    conn.close()
    print(f"Listo: {db_path}")


if __name__ == "__main__":
    main()
