#!/usr/bin/env python3
"""Extract a named style (e.g. SemiCondensed) from a variable TTF and save as a static TTF.

Usage: python extract_style.py --font bahnschrift.ttf --style SemiCondensed
"""
import argparse, os, sys, re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def get_name(name_table, nameID):
    r = name_table.getName(nameID, 3, 1, 0x409) or name_table.getName(nameID, 1, 0, 0)
    if r:
        return str(r)
    for rec in name_table.names:
        if rec.nameID == nameID:
            try:
                return str(rec)
            except Exception:
                continue
    return None


def normalize(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def find_and_instantiate(font_path: str, style: str) -> str:
    tt = TTFont(font_path)
    style_norm = normalize(style)
    # if variable with fvar and instances
    if 'fvar' in tt:
        fvar = tt['fvar']
        names = tt['name']
        for inst in getattr(fvar, 'instances', []):
            name_id = getattr(inst, 'subfamilyNameID', None) or getattr(inst, 'nameID', None)
            if not name_id:
                continue
            inst_name = get_name(names, name_id)
            if not inst_name:
                continue
            if style_norm in normalize(inst_name):
                coords = dict(getattr(inst, 'coordinates', {}))
                instanced = instantiateVariableFont(tt, coords, inplace=False)
                base = os.path.splitext(os.path.basename(font_path))[0]
                out_name = f"{base}.{style.replace(' ','')}.ttf"
                out_path = os.path.join(os.path.dirname(font_path) or '.', out_name)
                instanced.save(out_path)
                return out_path

    # Fallback: if font filename or name table contains style, copy original
    base = os.path.splitext(os.path.basename(font_path))[0]
    name_table = tt['name'] if 'name' in tt else None
    if style_norm in normalize(os.path.basename(font_path)) or (name_table and any(style_norm in normalize(str(n)) for n in name_table.names)):
        out_name = f"{base}.{style.replace(' ','')}.ttf"
        out_path = os.path.join(os.path.dirname(font_path) or '.', out_name)
        with open(font_path, 'rb') as r, open(out_path, 'wb') as w:
            w.write(r.read())
        return out_path

    return ''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--font','-f', required=True)
    p.add_argument('--style','-s', required=True)
    a = p.parse_args()
    out = find_and_instantiate(a.font, a.style)
    if out:
        print('Wrote', out)
        sys.exit(0)
    print('Style not found or could not be instantiated')
    sys.exit(2)


if __name__ == '__main__':
    main()
