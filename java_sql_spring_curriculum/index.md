---
layout: default
title: Java・SQL・Spring（TERASOLUNA）学習カリキュラム概要
---
<div class="hero">
  <h1><span class="nowrap-phrase">Java・SQL・Spring（TERASOLUNA）</span><span class="nowrap-phrase">学習カリキュラム</span></h1>
  <p>Java の基礎研修を終えた新人〜若手エンジニア向けの、20日間の学習プログラムです。Java・SQL の実践演習から、TERASOLUNA を使った ToDo アプリの開発までを順番に学びます。</p>
  <div class="hero-actions">
    <a class="is-primary" href="{{ '/phase0/setup' | relative_url }}">Phase0 から始める</a>
    <a href="#curriculum">Day の一覧へ</a>
    <a href="{{ '/spec' | relative_url }}">カリキュラム統一仕様</a>
  </div>
</div>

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
- ToDoアプリケーション：ToDoの作成・更新・完了・削除、検索とページ切り替え、ログインと利用者ごとのアクセス制御
- 業務ルール（件数の上限、他人のデータを扱えないこと、同時に更新されたときの楽観ロック・行ロック）を守る実装と、それを確かめるテスト

## Day の一覧 {#curriculum}

各 Day は「問題」と「解答例」の2ページです。左のメニュー（スマホでは左上の ≡）からも、いつでも移動できます。

{% include phase-cards.html %}

Phase 3 の進め方：

- **1周目（Day 12〜16）**：TERASOLUNA公式の「Todoアプリ チュートリアル」と「セキュリティチュートリアル」と同じ範囲を、下の層から順に作ります。公式の手順書と見比べながら進められます。
- **2周目（Day 17〜19）**：Day17 は認可と行ロック、Day18 は更新と楽観ロック、Day19 は検索と相関チェックを扱います。
- **Day 20**：仕様との照合、例外処理、テストとレビューで、作ったアプリを見直します。アカウント登録と期限日は修了後の発展課題です。

## 修了後の発展課題

Day19 の完成形から選べる課題です。どちらも本編20日間の修了条件には含めません。

| 課題 | 学ぶこと | 解答 |
|---|---|---|
| [発展A：アカウント登録](phase3/account) | 重複登録の防止とハッシュ化 | [解答A](phase3/answers/account) |
| [発展B：期限日](phase3/deadline) | 要件から各層の変更とテストを設計 | [解答B](phase3/answers/deadline) |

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
