#!/usr/bin/env python3
"""Merge audited AX labels; restrict gallery records to the actual 2026 event.
Run before build_bundle.py. HackMIT acquisition is recorded separately.
"""
import json
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'app/data'
INPUT = ROOT / 'analysis/axhm2026'

def load(p):
    return json.loads(p.read_text())

def save(p, value):
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def main():
    topics = load(DATA / 'topics_legacy15.json')
    canonical = {t.replace(' ', ''): t for t in topics}
    labels = {}
    for i in range(6):
        batch = load(INPUT / f'ax26_tag_batch_{i}.json')
        result = load(INPUT / f'ax26_tag_result_{i}.json')
        assert [x['id'] for x in batch] == [x['id'] for x in result], f'Batch {i} order mismatch'
        for x in result:
            assert x['id'] not in labels, 'Duplicate label'
            assert x['confidence'] in ('high', 'mid', 'low')
            labels[x['id']] = (canonical[x['topic'].replace(' ', '')], x['confidence'])
    raw = load(INPUT / 'ax2026_raw.json')
    selected = {x['id']: x for x in raw if x['eventSlug'] == 'advx-2026' or 'advx-2026' in x.get('submissionEventSlugs', [])}
    works = []
    for w in load(INPUT / 'ax2026_works_untagged.json'):
        if w['id'] not in selected:
            continue
        w['topic'], w['topic_conf'] = labels[w['id']]
        r = selected[w['id']]
        w['event_slug'] = 'advx-2026'
        if r.get('awards'):
            w['award'] = ' · '.join(r['awards'])
        works.append(w)
    assert len(works) == len(selected) == len({w['id'] for w in works})
    save(DATA / 'works/ax26.json', works)
    save(INPUT / 'ax2026_import_audit.json', {
        'source': 'https://gallery.adventure-x.cn/projects',
        'raw_count': len(raw), 'included_count': len(works),
        'event_filter': 'eventSlug == advx-2026 OR advx-2026 in submissionEventSlugs',
        'raw_event_counts': dict(Counter(x['eventSlug'] for x in raw)),
        'excluded_count': len(raw) - len(works),
        'topic_counts': dict(Counter(x['topic'] for x in works)),
        'confidence_counts': dict(Counter(x['topic_conf'] for x in works)),
        'label_basis': 'Existing six content-based primary-topic batches; whitespace normalized to topics.json',
    })
    print(f'AX 2026: {len(works)} imported; {len(raw)-len(works)} other-event records excluded')

if __name__ == '__main__':
    main()
