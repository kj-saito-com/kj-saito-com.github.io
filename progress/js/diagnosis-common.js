// 診断の画面（受講者・講師）で共通に使うもの（仕様/段3b_診断と提出.md §5・§6）
import { el } from './common.js';
import { renderParts } from './lib/parts.js';

export const SET_NAME = { 1: '2日目の診断', 2: '10日目の確かめ直し' };
export const KIND_NAME = { read: '読む', explain: '説明する', write: '書く', fix: '直す' };
export const STATUS_NAME = { confirmed: '確認済み', needs_study: '要学習', unknown: '未確認' };
export const RESULT_NAME = { correct: '正', incorrect: '誤', ok: '可', ng: '不可', not_judged: '判定なし', not_submitted: '未提出' };

export const when = (t) => new Date(t).toLocaleString('ja-JP');
export const body = (parts) => renderParts(el, parts);

// 課程の並び → 単元の並びの順にした、単元の一覧
export function sortUnits(units, courses) {
  const order = new Map(courses.map((c) => [c.id, c.sort_order]));
  return [...units].sort((a, b) => order.get(a.course_id) - order.get(b.course_id) || a.sort_order - b.sort_order);
}

// 答え（欄ごと）。欄が1つで名前が「答え」「SQL」のときは名前を出さない
export function answersView(parts, answers) {
  return answers.map((a, i) => [
    answers.length > 1 || (parts?.[i] ?? '').includes('/') ? el('p', { className: 'mono', text: parts?.[i] ?? `${i + 1}つ目` }) : null,
    el('pre', { className: 'answer', text: a === '' ? '（空）' : a }),
  ]).flat().filter(Boolean);
}

// 表の形の結果。NULL は文字の「NULL」と見分けられるように印を付ける
export function rowsTable(columns, rows, total = rows.length) {
  return el('div', { className: 'sql-table' },
    el('table', {},
      columns ? el('thead', {}, el('tr', {}, ...columns.map((c) => el('th', { text: c })))) : null,
      el('tbody', {}, ...rows.map((r) => el('tr', {}, ...r.map((v) => (v === null ? el('td', { className: 'null', text: 'NULL' }) : el('td', { text: v }))))))),
    el('p', { text: total > rows.length ? `${rows.length}行を表示。ほかに ${total - rows.length} 行` : `${total}行` }));
}
