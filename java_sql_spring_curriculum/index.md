---
layout: default
title: Java・SQL・Spring（TERASOLUNA）学習カリキュラム概要
---
# Java・SQL・Spring（TERASOLUNA）学習カリキュラム概要

## カリキュラムの目的
本カリキュラムは、Javaの基礎研修を終えた新人〜若手エンジニアを対象に、Java・SQL・Spring（TERASOLUNA）を使った業務Webアプリケーション開発を身につけるための20日間の学習プログラムです。入出力処理やコレクション操作などの基本から、HTTPやセッションといったWebの仕組み、Gitによる資産管理、実践的なWebアプリケーション開発までを順番に学習します。

## 対象者
- Javaの基礎研修を終えた新人〜若手エンジニア
- Javaの文法（クラス、継承、インタフェース、コレクション、例外）は書ける
- HTTP、セッション、Gitによる資産管理、SQL、Webアプリ開発は、このカリキュラムで学ぶ
- 今後TERASOLUNAを用いた業務開発に従事予定

## はじめに読むページ
- [カリキュラム統一仕様（ToDoアプリ設計書）](spec)：使う技術とバージョン、Phase3で作るToDoアプリのテーブル・クラス・URLの決まりごと
- [Phase0: 開発環境の準備](phase0/setup)：Day1の前にパソコンの準備をします
- [Phase0: Gitによる資産管理](phase0/git)：毎日の演習の提出に使います

## 学習期間
- 事前準備（Phase0）＋全20日間（1人月）
- 1日あたり5〜6時間の学習時間を想定（実務内トレーニング）

## 全体構成（3フェーズ）
- **Phase 1（Day 1〜5）**：Java理解度確認（実践的なコード演習中心）
- **Phase 2（Day 6〜10）**：SQL応用（JOIN・サブクエリ・集計・トラブルシュート演習）
- **Phase 3（Day 11〜20）**：Spring（TERASOLUNAスタイル）でのWebアプリ開発実践

## 使用技術
- 言語：Java 21
- DB：PostgreSQL 18
- フレームワーク：TERASOLUNA Server Framework for Java 5.11.0（Spring MVC, Spring Security, MyBatis）
- APサーバ：Apache Tomcat 11
- 資産管理：Git / GitHub
- 詳しくは[カリキュラム統一仕様](spec)を参照してください

## 最終成果物
- ToDoアプリケーション：ToDoの作成・更新・完了・削除、検索とページ切り替え、ログインとアカウント登録
- 業務ルール（件数の上限、他人のデータを扱えないこと、同時に更新されたときの楽観ロック・行ロック）を守る実装と、それを確かめるテスト

## 各フェーズの詳細

### Phase 1: Java理解度確認（Day 1〜5）
Java言語の基本的な機能から応用的な概念まで、実践的な演習を通じて理解度を確認・強化します。

- **Day 1**: <a href="phase1/day1">入出力処理の基本と応用 </a>
- **Day 2**: <a href="phase1/day2">コレクションフレームワークの効果的な活用</a>
- **Day 3**: <a href="phase1/day3">ラムダ式と匿名クラスの適切な使い分け</a>
- **Day 4**: <a href="phase1/day4">例外処理の設計と実装</a>
- **Day 5**: <a href="phase1/day5">Stream APIとループ処理の比較と選択</a>

### Phase 2: SQL応用（Day 6〜10）
PostgreSQLを使用した実践的なSQL操作、パフォーマンスチューニング、トラブルシューティングを学びます。

- **Day 6**: <a href="phase2/day6">PostgreSQL環境構築と基本操作</a>
- **Day 7**: <a href="phase2/day7">複雑なJOINとサブクエリの活用</a>
- **Day 8**: <a href="phase2/day8">集計関数と分析関数の実践的活用</a>
- **Day 9**: <a href="phase2/day9">SQLパフォーマンスチューニングの実践</a>
- **Day 10**: <a href="phase2/day10">SQLトラブルシューティングとトランザクション管理</a>

### Phase 3: Spring（TERASOLUNA）でのWebアプリ開発実践（Day 11〜20）
TERASOLUNAフレームワークを使用したWebアプリケーション開発の全工程を学び、実際にToDoアプリケーションを構築します。

- **1周目（Day 12〜16）**：TERASOLUNA公式の「Todoアプリ チュートリアル」と「セキュリティチュートリアル」と同じ範囲を、下の層から順に作ります。公式の手順書と見比べながら進められます。
- **2周目（Day 17〜19）**：機能を1つ足すたびに、テーブルから画面までの全部の層を直します。
- **Day 20**：仕様との照合、例外処理、テストとレビュー、追加課題で、作ったアプリを見直します。

- **Day 11**: <a href="phase3/day11">Webアプリの仕組みとSpringの基本（DI・AOP）</a>
- **Day 12**: <a href="phase3/day12">TERASOLUNAの全体像とブランクプロジェクトの起動</a>
- **Day 13**: <a href="phase3/day13">ドメイン層とRepository（MyBatis）</a>
- **Day 14**: <a href="phase3/day14">Service層（業務ルール、例外、トランザクション、Mockitoによるテスト）</a>
- **Day 15**: <a href="phase3/day15">アプリケーション層（Controller、Form、入力チェック、JSP）</a>
- **Day 16**: <a href="phase3/day16">ログイン（Spring Security）</a>
- **Day 17**: <a href="phase3/day17">ToDoの持ち主と更新（楽観ロック）</a>
- **Day 18**: <a href="phase3/day18">検索とページ切り替え、行ロック</a>
- **Day 19**: <a href="phase3/day19">アカウント登録</a>
- **Day 20**: <a href="phase3/day20">総合演習（動作確認、例外処理、テストとレビュー、追加課題）</a>

## 学習の進め方
1. 各日のトピックに関する解説を読む
2. 実践課題（演習）に取り組む
3. 解答例と照らし合わせて理解を深める
4. 解説と補足を読んで知識を定着させる
5. 実務での活用シーンを意識する

## 重視するポイント
- 本質的な理解と応用力の養成
- 実務で使える設計思想とコード品質
- 保守性を重視した実装手法
- TERASOLUNAガイドラインに準拠した構成

## 最終目標
- Java・SQL・Spring（TERASOLUNA）の体系的な理解
- 実務で活用できる実践的なスキルの習得
- 保守性の高いWebアプリケーション開発能力の獲得

## サイトマップ
<details open><summary>サイトマップ</summary>

<ul>
<li>Day 1: <a href="phase1/day1">入出力処理の基本と応用 </a></li>
<li>Day 1: <a href="phase1/answers/day1">解答例</a></li>
<li>Day 2: <a href="phase1/day2">コレクションフレームワークの効果的な活用</a></li>
<li>Day 2: <a href="phase1/answers/day2">解答例</a></li>
<li>Day 3: <a href="phase1/day3">ラムダ式と匿名クラスの適切な使い分け</a></li>
<li>Day 3: <a href="phase1/answers/day3">解答例</a></li>
<li>Day 4: <a href="phase1/day4">例外処理の設計と実装</a></li>
<li>Day 4: <a href="phase1/answers/day4">解答例</a></li>
<li>Day 5: <a href="phase1/day5">Stream APIとループ処理の比較と選択</a></li>
<li>Day 5: <a href="phase1/answers/day5">解答例</a></li>

<li>Day 6: <a href="phase2/day6">PostgreSQL環境構築と基本操作</a></li>
<li>Day 6: <a href="phase2/answers/day6">解答例</a></li>
<li>Day 7: <a href="phase2/day7">複雑なJOINとサブクエリの活用</a></li>
<li>Day 7: <a href="phase2/answers/day7">解答例</a></li>
<li>Day 8: <a href="phase2/day8">集計関数と分析関数の実践的活用</a></li>
<li>Day 8: <a href="phase2/answers/day8">解答例</a></li>
<li>Day 9: <a href="phase2/day9">SQLパフォーマンスチューニングの実践</a></li>
<li>Day 9: <a href="phase2/answers/day9">解答例</a></li>
<li>Day 10: <a href="phase2/day10">SQLトラブルシューティングとトランザクション管理</a></li>
<li>Day 10: <a href="phase2/answers/day10">解答例</a></li>

<li>Day 11: <a href="phase3/day11">Webアプリの仕組みとSpringの基本（DI・AOP）</a></li>
<li>Day 11: <a href="phase3/answers/day11">解答例</a></li>
<li>Day 12: <a href="phase3/day12">TERASOLUNAの全体像とブランクプロジェクトの起動</a></li>
<li>Day 12: <a href="phase3/answers/day12">解答例</a></li>
<li>Day 13: <a href="phase3/day13">ドメイン層とRepository（MyBatis）</a></li>
<li>Day 13: <a href="phase3/answers/day13">解答例</a></li>
<li>Day 14: <a href="phase3/day14">Service層（業務ルール、例外、トランザクション、Mockitoによるテスト）</a></li>
<li>Day 14: <a href="phase3/answers/day14">解答例</a></li>
<li>Day 15: <a href="phase3/day15">アプリケーション層（Controller、Form、入力チェック、JSP）</a></li>
<li>Day 15: <a href="phase3/answers/day15">解答例</a></li>
<li>Day 16: <a href="phase3/day16">ログイン（Spring Security）</a></li>
<li>Day 16: <a href="phase3/answers/day16">解答例</a></li>
<li>Day 17: <a href="phase3/day17">ToDoの持ち主と更新（楽観ロック）</a></li>
<li>Day 17: <a href="phase3/answers/day17">解答例</a></li>
<li>Day 18: <a href="phase3/day18">検索とページ切り替え、行ロック</a></li>
<li>Day 18: <a href="phase3/answers/day18">解答例</a></li>
<li>Day 19: <a href="phase3/day19">アカウント登録</a></li>
<li>Day 19: <a href="phase3/answers/day19">解答例</a></li>
<li>Day 20: <a href="phase3/day20">総合演習（動作確認、例外処理、テストとレビュー、追加課題）</a></li>
<li>Day 20: <a href="phase3/answers/day20">解答例</a></li>
</ul>
</details>