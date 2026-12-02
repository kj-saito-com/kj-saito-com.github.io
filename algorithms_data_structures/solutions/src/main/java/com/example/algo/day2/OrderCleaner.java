package com.example.algo.day2;

import java.util.List;

/**
 * 演習3：注文一覧から、キャンセルされた注文を取り除く。
 */
public class OrderCleaner {

    /**
     * rows から、キャンセルされた注文（cancelled が true の行）をすべて取り除く。
     * 新しいリストは作らず、渡された rows そのものを書き換える。残す行の順番は変えない。
     *
     * <p>条件：
     * <ul>
     *   <li>キャンセルされた注文が続いていても、すべて取り除く</li>
     *   <li>20万行（半分がキャンセル）の ArrayList でも、1秒以内に終わる</li>
     * </ul>
     */
    public void removeCancelled(List<OrderRow> rows) {
        // removeIf は、残す要素を前に詰めながら1回だけ走査する。ArrayList でも LinkedList でも O(n)
        rows.removeIf(OrderRow::cancelled);
    }
}
