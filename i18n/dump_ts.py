#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dump rcssmonitor_zh_CN.ts messages into a compact TSV for translation."""
import os
import sys
import xml.etree.ElementTree as ET

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rcssmonitor_zh_CN.ts')
tree = ET.parse(path)
root = tree.getroot()

rows = []
i = 0
numerus = 0
for ctx in root.findall('context'):
    name = ctx.find('name')
    name = name.text if name is not None else '?'
    for msg in ctx.findall('message'):
        i += 1
        src = msg.find('source')
        src = src.text if src is not None else ''
        if msg.get('numerus') == 'yes':
            numerus += 1
        loc = msg.find('location')
        line = loc.get('line') if loc is not None else ''
        tr = msg.find('translation')
        state = tr.get('type') if tr is not None else '?'
        rows.append('%d\t%s\t%s\t[%s]\t%s' % (
            i, name, line, state, src.replace('\n', '\\n').replace('\t', ' ')))

out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src_strings.txt')
with open(out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(rows) + '\n')
print('messages=%d context=%d numerus=%d -> %s' % (i, len(root.findall('context')), numerus, out))
