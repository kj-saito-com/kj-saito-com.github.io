"""検索とモデルに送る文章が、公開版のページの記録（_data/records.yml）と同じになることを確かめる"""
import unittest

import yaml

from secretary import data, rag

RECORDS = yaml.safe_load((data.DATA / 'records.yml').read_text(encoding='utf-8'))
INDEX_OF = {v['built_at']: k for k, v in data.INDEXES.items()}


class PageRecordsTest(unittest.TestCase):
    def test_records_match_local_search(self):
        prompt = data.load_prompt()
        for name, r in RECORDS.items():
            with self.subTest(record=name):
                index_id = INDEX_OF[r['index_built_at']]
                in_index = data.index_documents(index_id)
                self.assertEqual([d['id'] for d in in_index], r['index'])
                results = rag.search(r['question'], in_index, k=prompt['k'])
                self.assertEqual([{'doc': d['id'], 'score': s} for s, d in results], r['results'])
                sent = [d for _, d in results]
                answer, cited, unknown = rag.split_citations(r['output'], sent)
                self.assertEqual(answer, r['answer'])
                self.assertEqual([c if c == 'state' else c['id'] for c in cited], r['citations'])
                self.assertEqual(unknown, [])

    def test_record_a_does_not_contain_change_notice(self):
        """記録A：変更連絡は検索対象に入らない。記録B：変更連絡もモデルに渡る"""
        a = data.index_documents('wednesday')
        self.assertNotIn('change-notice', [d['id'] for d in a])
        b = rag.search('土曜のボードゲーム会、何時集合？', data.index_documents('latest'))
        self.assertEqual([d['id'] for _, d in b], ['first-notice', 'change-notice'])


class PromptTest(unittest.TestCase):
    def test_prompt_has_numbered_documents_and_question(self):
        docs = data.load_documents()[:2]
        text = rag.build_prompt('指示', '質問です', docs, '【確定した予定】未登録')
        self.assertEqual(text, '指示\n\n【確定した予定】未登録\n\n[資料1] 真帆（共同幹事）・水曜 18:00\n' + docs[0]['body']
                         + '\n\n[資料2] 真帆（共同幹事）・木曜 19:10\n' + docs[1]['body'] + '\n\n質問：質問です')

    def test_page_template_matches(self):
        """公開版のページ（_includes/record.html）も、同じ並びで送った文章を出している"""
        include = (data.DATA.parent / '_includes' / 'record.html').read_text(encoding='utf-8')
        docs = data.load_documents()
        self.assertIn(rag.schedule_line(None, docs), include)
        confirmed = rag.schedule_line({'meet_time': 'M', 'confirmed_by': 'B', 'evidence': 'change-notice'}, docs)
        self.assertEqual(confirmed, '【確定した予定】土曜のボードゲーム会：集合 M（Bが確定。根拠：変更連絡）')
        self.assertIn('【確定した予定】土曜のボードゲーム会：集合 {{ r.schedule.meet_time }}（{{ r.schedule.confirmed_by }}が確定。根拠：{{ ev.title }}）', include)
        self.assertIn('{{ site.data.prompt.instructions | escape }}\n\n{{ state_line }}', include)
        self.assertIn('[資料{{ forloop.index }}] {{ d.sender }}・{{ d.posted }}', include)
        self.assertIn('質問：{{ r.question | escape }}', include)

    def test_split_citations(self):
        docs = data.load_documents()[:2]
        answer, cited, unknown = rag.split_citations('15時です。[確定した予定][資料2][資料2][資料5]', docs)
        self.assertEqual(answer, '15時です。')
        self.assertEqual(cited, ['state', docs[1]])
        self.assertEqual(unknown, ['5'])

    def test_citation_with_spaces_or_fullwidth(self):
        docs = data.load_documents()[:2]
        answer, cited, unknown = rag.split_citations('集合は 15 時です [資料 2]［資料１］', docs)
        self.assertEqual(answer, '集合は 15 時です')
        self.assertEqual([d['id'] for d in cited], ['change-notice', 'first-notice'])

    def test_no_match_returns_empty(self):
        self.assertEqual(rag.search('xyz', data.load_documents()), [])


if __name__ == '__main__':
    unittest.main()


class TipsTest(unittest.TestCase):
    def test_day1_tips_shows_the_same_search(self):
        """第1回の Tips に載せたコードは、このアプリの search と同じ"""
        import inspect
        page = (data.DATA.parent / 'day1.md').read_text(encoding='utf-8')
        self.assertIn(inspect.getsource(rag.search), page)
