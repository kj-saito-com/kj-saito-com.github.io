#!/usr/bin/env python3
"""公開版のページの実行記録に出した「送った文章（全文）」が、ローカル版のアプリが作る文章と同じかを確かめる。

使い方: python3 .github/ai-secretary-check/check_prompts.py 組み立てたサイトのフォルダ（_site/ai_secretary など）
ローカル版の secretary/rag.py と data.py（標準ライブラリだけで動く）を読み込んで、同じ質問・確定した予定・資料から文章を作り、比べる。
"""
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'ai_secretary', 'app')))
from secretary import data, orchestrate, rag  # noqa: E402


def text(fragment):
    return html.unescape(re.sub(r'<[^>]+>', '', fragment)).strip()


def main(site):
    documents = data.load_documents()
    by_label = {f"{d['title']}（{d['sender']}・{d['posted']}）": d for d in documents}
    instructions = data.load_prompt()['instructions']
    errors, checked, seen = [], 0, set()
    for name in sorted(os.listdir(site)):
        if not name.endswith('.html'):
            continue
        page = open(os.path.join(site, name), encoding='utf-8').read()
        for m in re.finditer(r'<div class="record" id="record-(\w+)">(.*?)<p class="trace-note">', page, re.S):
            rid, block = m.group(1), m.group(2)
            if rid in seen:
                continue
            seen.add(rid)
            question = text(re.search(r'<div class="msg msg-user">.*?<p>(.*?)</p>', block, re.S).group(1))
            # 確定した予定の行は、ページの文ではなく、記録の値（属性）からアプリの関数で作る
            attrs = dict(re.findall(r'data-([a-z-]+)="([^"]*)"', re.search(r'<p class="trace-state"([^>]*)>', block).group(1)))
            schedule = ({'meet_time': html.unescape(attrs['meet-time']), 'evidence': html.unescape(attrs['evidence']),
                         'confirmed_by': html.unescape(attrs['confirmed-by'])} if 'meet-time' in attrs else None)
            state_line = rag.schedule_line(schedule, documents)
            shown_state = text(re.search(r'<p class="trace-state"[^>]*>(.*?)</p>', block, re.S).group(1))
            if shown_state != state_line:
                errors.append(f'{name} 記録{rid}：確定した予定の行が違う\n--- ページ\n{shown_state}\n--- アプリ\n{state_line}')
            sent_ul = re.search(r'<ul class="trace-sent">(.*?)</ul>', block, re.S).group(1)
            sent = [by_label[re.sub(r'^資料\d+', '', text(li))] for li in re.findall(r'<li>(.*?)</li>', sent_ul, re.S)]
            shown = text(re.search(r'<pre class="trace-prompt"><code>(.*?)</code></pre>', block, re.S).group(1))
            expected = rag.build_prompt(instructions, question, sent, state_line)
            if shown != expected:
                errors.append(f'{name} 記録{rid}：ページの送った文章が、アプリの作る文章と違う\n--- ページ\n{shown}\n--- アプリ\n{expected}')
            checked += 1
        # 第4回の実行記録：頼みごとを読ませた文章も、アプリの作る文章と同じか
        for m in re.finditer(r'<div class="record run" id="run-(\w+)">(.*?)</details>', page, re.S):
            rid, block = m.group(1), m.group(2)
            if 'run-' + rid in seen:
                continue
            seen.add('run-' + rid)
            request = text(re.search(r'<div class="msg msg-user">.*?<p>(.*?)</p>', block, re.S).group(1))
            shown = text(re.search(r'<pre class="trace-prompt"><code>(.*?)</code></pre>', block, re.S).group(1))
            expected = orchestrate.build_request_prompt(data.load_prompt()['request_instructions'], request)
            if shown != expected:
                errors.append(f'{name} 記録{rid}：頼みごとを読ませた文章が、アプリの作る文章と違う\n--- ページ\n{shown}\n--- アプリ\n{expected}')
            checked += 1
    if os.path.exists(os.path.join(site, 'day4.html')) and not any(k.startswith('run-') for k in seen):
        errors.append('day4.html：第4回の実行記録（run-…）が見つからない')
    if errors or not checked:
        print('\n'.join(['NG:'] + errors) if errors else 'NG: 実行記録が見つからない')
        return 1
    print(f'OK  実行記録 {checked} 個の、送った文章がアプリと同じ')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
