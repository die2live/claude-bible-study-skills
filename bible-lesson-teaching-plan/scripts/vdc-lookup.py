#!/usr/bin/env python3
"""Look up Bible passages in the Romanian VDC (Dumitru Cornilescu) text.

Usage:
    python vdc_lookup.py "Geneza 1:27-28" "1 Corinteni 6:12-20"
    python vdc_lookup.py "Efeseni 5:3-4, 1 Corinteni 6:9"
    python vdc_lookup.py --list-books

Accepted forms:
    Book C:V              one verse
    Book C:V-V2           verse range within one chapter
    Book C:V-C2:V2        range across chapters
    Book C                whole chapter
Separate several references with semicolons or commas that are followed by a
book name. Book names are matched without regard to diacritics or case, and
common abbreviations (Gen, Lev, 1 Cor, Rom ...) are accepted.

Output: one line per verse, prefixed by "Book C:V". Unknown books or missing
verses are reported on stderr, so a wrong reference never silently prints nothing.
"""
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

XML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "references", "VDC-Romanian-Bible.xml")

# Book order of the Protestant canon, as numbered in the XML (1 = Geneza ... 66 = Apocalipsa).
BOOKS = [
    ("Geneza", "Gen Geneza Gn"),
    ("Exodul", "Exod Ex"),
    ("Levitic", "Lev Lv"),
    ("Numeri", "Num Nm"),
    ("Deuteronom", "Deut Dt"),
    ("Iosua", "Ios Iz"),
    ("Judecători", "Jud Judec"),
    ("Rut", ""),
    ("1 Samuel", "1 Sam 1Sam"),
    ("2 Samuel", "2 Sam 2Sam"),
    ("1 Imparati", "1 Imp 1 Regi 1Imp"),
    ("2 Imparati", "2 Imp 2 Regi 2Imp"),
    ("1 Cronici", "1 Cron 1Cr"),
    ("2 Cronici", "2 Cron 2Cr"),
    ("Ezra", "Ezr"),
    ("Neemia", "Neem Ne"),
    ("Estera", "Est"),
    ("Iov", "Iov Job"),
    ("Psalmii", "Psalmul Psalm Psalmi Ps"),
    ("Proverbe", "Prov Pr"),
    ("Eclesiastul", "Ecl Eccl"),
    ("Cântarea Cântărilor", "Cantarea Cantarilor Cant Cântarea Cântarea"),
    ("Isaia", "Is"),
    ("Ieremia", "Ier Ier."),
    ("Plângerile lui Ieremia", "Plangerile Plangeri Plang"),
    ("Ezechiel", "Ez"),
    ("Daniel", "Dan"),
    ("Osea", "Os"),
    ("Ioel", "Ioil Ioel"),
    ("Amos", "Am"),
    ("Obadia", "Abd"),
    ("Iona", "Ion"),
    ("Mica", "Mic"),
    ("Naum", "Nah"),
    ("Habacuc", "Hab"),
    ("Ţefania", "Tefania Ţef Sof"),
    ("Hagai", "Hag"),
    ("Zaharia", "Zah"),
    ("Maleahi", "Mal"),
    ("Matei", "Mat Mt"),
    ("Marcu", "Mar Mc"),
    ("Luca", "Lc"),
    ("Ioan", "In Joh"),
    ("Faptele Apostolilor", "Fapte Fapt Fap"),
    ("Romani", "Rom Rm"),
    ("1 Corinteni", "1 Cor 1Cor"),
    ("2 Corinteni", "2 Cor 2Cor"),
    ("Galateni", "Gal"),
    ("Efeseni", "Ef"),
    ("Filipeni", "Filip Fil"),
    ("Coloseni", "Col"),
    ("1 Tesaloniceni", "1 Tes 1Tes"),
    ("2 Tesaloniceni", "2 Tes 2Tes"),
    ("1 Timotei", "1 Tim 1Tim"),
    ("2 Timotei", "2 Tim 2Tim"),
    ("Tit", ""),
    ("Filimon", "Filem"),
    ("Evrei", "Evr"),
    ("Iacov", "Iac"),
    ("1 Petru", "1 Pet 1Pet"),
    ("2 Petru", "2 Pet 2Pet"),
    ("1 Ioan", "1 In 1Ioan"),
    ("2 Ioan", "2 In 2Ioan"),
    ("3 Ioan", "3 In 3Ioan"),
    ("Iuda", "Iud"),
    ("Apocalipsa", "Apoc Ap"),
]


def norm(text):
    """Lowercase, strip diacritics and punctuation, collapse spaces."""
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    plain = re.sub(r"[.\-]", " ", plain.lower())
    return re.sub(r"\s+", " ", plain).strip()


def build_index():
    """Map each normalized book name or alias to its book number."""
    index = {}
    for number, (name, aliases) in enumerate(BOOKS, start=1):
        # Numbered books ("1 Corinteni") and plain names both go in whole.
        forms = [name] + re.findall(r"[123] \w+|\w+", aliases)
        for form in forms:
            index.setdefault(norm(form), number)
    return index


BOOK_INDEX = build_index()
REF_RE = re.compile(
    r"^\s*(?P<book>(?:[123] )?[^\d:]+?)\s+(?P<chapter>\d+)"
    r"(?::(?P<v1>\d+)(?:-(?:(?P<c2>\d+):)?(?P<v2>\d+))?)?\s*$"
)


def load_bible():
    tree = ET.parse(XML_PATH)
    verses = {}  # (book, chapter, verse) -> text
    chapters = {}  # (book, chapter) -> max verse
    for book in tree.iter("book"):
        b = int(book.get("number"))
        for chapter in book.findall("chapter"):
            c = int(chapter.get("number"))
            last = 0
            for verse in chapter.findall("verse"):
                v = int(verse.get("number"))
                verses[(b, c, v)] = (verse.text or "").strip()
                last = max(last, v)
            chapters[(b, c)] = last
    return verses, chapters


def parse_reference(ref):
    m = REF_RE.match(ref)
    if not m:
        raise ValueError(f"cannot parse reference: {ref!r}")
    book_key = norm(m.group("book"))
    if book_key not in BOOK_INDEX:
        raise ValueError(f"unknown book: {m.group('book')!r}")
    return (BOOK_INDEX[book_key], int(m.group("chapter")),
            m.group("v1"), m.group("c2"), m.group("v2"))


def lookup(ref, verses, chapters):
    book, chapter, v1, c2, v2 = parse_reference(ref)
    name = BOOKS[book - 1][0]
    if v1 is None:  # whole chapter
        wanted = [(book, chapter, v) for v in range(1, chapters.get((book, chapter), 0) + 1)]
    elif c2 is None and v2 is None:
        wanted = [(book, chapter, int(v1))]
    elif c2 is None:
        wanted = [(book, chapter, v) for v in range(int(v1), int(v2) + 1)]
    else:  # across chapters
        wanted = []
        for c in range(chapter, int(c2) + 1):
            start = int(v1) if c == chapter else 1
            end = int(v2) if c == int(c2) else chapters.get((book, c), 0)
            wanted += [(book, c, v) for v in range(start, end + 1)]
    lines = []
    for key in wanted:
        if key not in verses:
            lines.append(f"!! missing: {name} {key[1]}:{key[2]}")
        else:
            lines.append(f"{name} {key[1]}:{key[2]} {verses[key]}")
    return lines


def split_refs(arg):
    """Split on ';' or on ', ' when the next token starts with a book name."""
    parts = re.split(r";|,\s*(?=(?:[123] )?[^\d\s:,;][^\d:,;]*\s+\d)", arg)
    return [p.strip() for p in parts if p.strip()]


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    if argv == ["--list-books"]:
        for n, (name, aliases) in enumerate(BOOKS, start=1):
            print(f"{n:2d} {name}  ({aliases})")
        return 0
    verses, chapters = load_bible()
    status = 0
    for arg in argv:
        for ref in split_refs(arg):
            try:
                for line in lookup(ref, verses, chapters):
                    print(line)
                    if line.startswith("!!"):
                        status = 1
            except ValueError as err:
                print(f"!! {err}", file=sys.stderr)
                status = 1
            print()
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))