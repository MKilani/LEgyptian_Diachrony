"""
Build data/site_data.json from the two raw archives.

Usage:
    python scripts/prepare_data.py path/to/metadata.zip path/to/texts.zip

Requires: openpyxl (pip install openpyxl)

For every text this records: file id, genre (from $Genre in the metadata),
its period slot (reign or dynasty), its token count, and per-word counts keyed
by (transliteration, French gloss) pairs.
"""
import io, json, re, sys, zipfile, collections, os
import openpyxl

OUT = os.path.join(os.path.dirname(__file__), '..', 'data', 'site_data.json')

# Reigns in approximate chronological order (approx. start, BCE)
REIGN_ORDER = [
    "Amosis (Iahmès)", "Touthmosis Ier", "Touthmosis II", "Hatshepsout", "Touthmosis III",
    "Amenhotep II", "Touthmosis IV", "Amenhotep III", "Amenhotep IV / Akhénaton",
    "Toutankhaton / Toutankhamon", "Aÿ", "Horemheb", "Ramsès Ier", "Séthy Ier", "Ramsès II",
    "Mérenptah", "Séthy II", "Amenmès", "Siptah", "Sethnakht", "Ramsès III", "Ramsès IV",
    "Ramsès V", "Ramsès VI", "Ramsès VII", "Ramsès VIII", "Ramsès IX", "Ramsès X", "Ramsès XI",
    "Pinedjem I", "Pinedjem II", "Chechonq I", "Takelot I", "Osorkon II", "Takelot II",
    "Petoubastis", "Chechonq III", "Chechonq V", "Pi(ânkh)y", "Tefnakht", "Chabaka", "Taharqa",
    "Tantamani", "Psammétique I", "Apriès", "Amasis",
]
# Dynasty columns, in display order
DYN_DISPLAY = ["17e", "17e–18e", "18e", "18e–19e", "19e", "19e–20e", "20e", "20e–21e",
               "21e", "22e", "23e", "24e", "25e", "26e"]
# Metadata $Date labels that name a dynasty or a two-dynasty interval
DYN_META = {
    "17e dynastie": "17e", "17e-18e dynastie": "17e–18e", "18e dynastie": "18e",
    "18e-19e dynastie": "18e–19e", "19e dynastie": "19e", "19e-20e": "19e–20e",
    "20e dynastie": "20e", "20e-21e dynastie": "20e–21e", "21e dynastie": "21e",
    "22e dynastie": "22e", "23e dynastie": "23e", "24e dynastie": "24e",
    "25e dynastie": "25e", "26e dynastie": "26e",
}
# Each reign is assigned to the dynasty that ruled it (single dynasty only)
REIGN_DYNASTY = {
    "Amosis (Iahmès)": "18e", "Touthmosis Ier": "18e", "Touthmosis II": "18e",
    "Hatshepsout": "18e", "Touthmosis III": "18e", "Amenhotep II": "18e",
    "Touthmosis IV": "18e", "Amenhotep III": "18e", "Amenhotep IV / Akhénaton": "18e",
    "Toutankhaton / Toutankhamon": "18e", "Aÿ": "18e", "Horemheb": "18e",
    "Ramsès Ier": "19e", "Séthy Ier": "19e", "Ramsès II": "19e", "Mérenptah": "19e",
    "Séthy II": "19e", "Amenmès": "19e", "Siptah": "19e",
    "Sethnakht": "20e", "Ramsès III": "20e", "Ramsès IV": "20e", "Ramsès V": "20e",
    "Ramsès VI": "20e", "Ramsès VII": "20e", "Ramsès VIII": "20e", "Ramsès IX": "20e",
    "Ramsès X": "20e", "Ramsès XI": "20e",
    "Pinedjem I": "21e", "Pinedjem II": "21e",
    "Chechonq I": "22e", "Takelot I": "22e", "Osorkon II": "22e", "Takelot II": "22e",
    "Chechonq III": "22e", "Chechonq V": "22e",
    "Petoubastis": "23e",
    "Tefnakht": "24e",
    "Pi(ânkh)y": "25e", "Chabaka": "25e", "Taharqa": "25e", "Tantamani": "25e",
    "Psammétique I": "26e", "Apriès": "26e", "Amasis": "26e",
}
assert set(REIGN_DYNASTY) == set(REIGN_ORDER), set(REIGN_ORDER) ^ set(REIGN_DYNASTY)
assert set(REIGN_DYNASTY.values()) <= set(DYN_DISPLAY)
assert set(DYN_META.values()) <= set(DYN_DISPLAY)


def read_metadata(zf):
    genre, date = {}, {}
    for name in zf.namelist():
        if '__MACOSX' in name or not name.endswith('.txt'):
            continue
        fid = re.search(r'_(\d+)\.txt$', name).group(1)
        raw = zf.read(name).decode('utf-8', 'replace')
        g = re.search(r'^\$Genre:(.*)$', raw, re.M)
        d = re.search(r'^\$Date:(.*)$', raw, re.M)
        genre[fid] = g.group(1).strip() if g else '?'
        date[fid] = d.group(1).strip() if d else None
    return genre, date


def classify(date):
    """Return (reign_slot, dynasty_slot); -1 where a text does not belong to that chart."""
    if date in REIGN_ORDER:
        return REIGN_ORDER.index(date), DYN_DISPLAY.index(REIGN_DYNASTY[date])
    if date in DYN_META:
        return -1, DYN_DISPLAY.index(DYN_META[date])
    return -1, -1


def read_text(data_bytes):
    ws = openpyxl.load_workbook(io.BytesIO(data_bytes), read_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    ti, wi = hdr.index('translit'), hdr.index('word_transl')
    pairs = collections.Counter()
    for r in rows[1:]:
        if r is None or r[ti] is None:
            continue
        t = str(r[ti]).strip()
        if not t:
            continue
        g = r[wi]
        g = str(g).strip() if g is not None and str(g).strip() else None
        pairs[(t, g)] += 1
    return pairs


def main(meta_zip, texts_zip):
    with zipfile.ZipFile(meta_zip) as zm:
        genre_of, date_of = read_metadata(zm)
    genres = sorted(set(genre_of.values()),
                    key=lambda s: (-sum(1 for v in genre_of.values() if v == s), s))
    gidx = {g: i for i, g in enumerate(genres)}

    entries, elist = {}, []
    def eid(key):
        if key not in entries:
            entries[key] = len(elist)
            elist.append([key[1], key[0]])   # [gloss or null, transliteration]
        return entries[key]

    texts, skipped = [], 0
    with zipfile.ZipFile(texts_zip) as zt:
        names = sorted(n for n in zt.namelist()
                       if '__MACOSX' not in n and n.endswith('.xlsx'))
        for name in names:
            fid = re.search(r'(\d+)\.xlsx$', name).group(1)
            if fid not in genre_of:
                skipped += 1
                continue
            pairs = read_text(zt.read(name))
            ntok = sum(pairs.values())
            r_slot, d_slot = classify(date_of[fid])
            flat = []
            for key, c in pairs.items():
                flat.append(eid(key)); flat.append(c)
            texts.append({'f': int(fid), 'r': r_slot, 'd': d_slot,
                          'g': gidx[genre_of[fid]], 'n': ntok, 'p': flat})

    texts.sort(key=lambda t: t['f'])
    data = {'vocab': elist, 'genres': genres,
            'slots': {'r': REIGN_ORDER, 'd': DYN_DISPLAY}, 'texts': texts}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print(f'texts: {len(texts)} (skipped {skipped} without metadata)')
    print(f'entries: {len(elist)}  genres: {len(genres)}')
    print(f'reign tokens: {sum(t["n"] for t in texts if t["r"] >= 0)}')
    print(f'dynasty tokens: {sum(t["n"] for t in texts if t["d"] >= 0)}')
    print(f'texts in reign chart: {sum(1 for t in texts if t["r"] >= 0)}, '
          f'texts in dynasty chart: {sum(1 for t in texts if t["d"] >= 0)}')
    print(f'wrote {os.path.normpath(OUT)}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
