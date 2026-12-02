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
     *   <li>60万行（半分がキャンセル）の ArrayList でも、1秒以内に終わる</li>
     * </ul>
     */
    public void removeCancelled(List<OrderRow> rows) {
        // TODO: 演習3 このメソッドには、まちがいが2つある（結果がおかしくなる場合があり、しかも遅い）。
        //       実装前の問いに答えてから、直す。
        for (int i = 0; i < rows.size(); i++) {
            if (rows.get(i).cancelled()) {
                rows.remove(i);
            }
        }
    }
}
