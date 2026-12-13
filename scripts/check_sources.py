"""Verify source mirrors. The .alp remains the runnable project."""
from pathlib import Path
from xml.etree import ElementTree as et
doc=et.parse("model/AutoService.alp")
for p in sorted(Path('src').glob('*.java*')):
    code=p.read_text(encoding='utf-8').strip()
    tag='Text' if p.suffix=='.java' else 'AdditionalClassCode'
    assert any((e.text or '').strip()==code for e in doc.iter(tag)),str(p)
    print("MATCH",p)
