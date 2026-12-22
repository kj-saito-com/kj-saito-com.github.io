// 単元を決めるときの目安（仕様/段3b_診断と提出.md §4.2）。DOM を使わない。決めるのは講師で、ここでは決めない
// rows：その在籍・単元の割り当て（予備を含む）。{ kind, submission_id, result_1, verdict }
export function outcomeOf(row) {
  if (row.submission_id === null) return 'not_submitted';
  if (row.kind === 'read') return row.result_1 === 'match' ? 'correct' : 'incorrect';
  return row.verdict ?? 'not_judged';
}

export function guideline(rows) {
  const of = (kinds) => rows.filter((r) => kinds.includes(r.kind)).map(outcomeOf);
  const tally = (list, good) => ({ good: list.filter((o) => o === good).length, total: list.length });
  const write = tally(of(['write', 'fix']), 'ok');
  const explain = tally(of(['explain']), 'ok');
  const read = tally(of(['read']), 'correct');
  const all = rows.map(outcomeOf);
  return {
    write, explain, read,
    // その単元に無い種類は見ない（0/0 は満たすとみなす）
    met: rows.length > 0 && write.good === write.total && explain.good === explain.total && read.good * 2 >= read.total,
    notSubmitted: all.filter((o) => o === 'not_submitted').length,
    notJudged: all.filter((o) => o === 'not_judged').length,
  };
}
