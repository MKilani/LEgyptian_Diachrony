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
# Dynasty slots, raw metadata labels, in display order
DYN_ORDER = ["17e dynastie", "17e-18e dynastie", "18e dynastie", "18e-19e dynastie",
             "19e dynastie", "19e-20e", "20e dynastie", "20e-21e dynastie", "21e dynastie",
             "22e dynastie", "23e dynastie", "25e dynastie", "26e dynastie"]
DYN_DISPLAY = [d.replace(' dynastie', '').replace('-', '–') for d in DYN_ORDER]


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
    """Return (kind, slot_index) where kind is 'r', 'd' or None."""
    if date in REIGN_ORDER:
        return 'r', REIGN_ORDER.index(date)
    if date in DYN_ORDER:
        return 'd', DYN_ORDER.index(date)
    return None, -1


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
            kind, s = classify(date_of[fid])
            r_slot = s if kind == 'r' else -1
            d_slot = s if kind == 'd' else -1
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
    print(f'wrote {os.path.normpath(OUT)}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
