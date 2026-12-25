package com.example.algo.day1;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習2：退会した会員の注文を探す。
 */
public class OrderMatcher {

    /**
     * 有効な会員の一覧に入っていない会員の注文を、元の順番のまま返す（遅い版。このメソッドは変更しない）。
     *
     * <p>orders の1件ごとに activeMemberIds.contains(…) を呼ぶ。
     * contains は先頭から見つかるまで1件ずつ比べるので、最悪の場合、注文 m 件 × 会員 n 件 = m×n 回 比べることになる。
     */
    public List<Order> findSlow(List<Order> orders, List<String> activeMemberIds) {
        List<Order> result = new ArrayList<>();
        for (Order order : orders) {
            if (!activeMemberIds.contains(order.memberId())) {
                result.add(order);
            }
        }
        return result;
    }

    /**
     * findSlow と同じ結果を返す（速い版）。
     *
     * <p>条件：
     * <ul>
     *   <li>結果は findSlow と同じ（同じ注文が、同じ順番で入っている）</li>
     *   <li>引数のリストは変更しない</li>
     *   <li>注文 10万件・会員 10万件でも、1秒以内に終わる</li>
     * </ul>
     */
    public List<Order> find(List<Order> orders, List<String> activeMemberIds) {
        // TODO: 演習2 ここを書き換えて、速くする。
        //       今は findSlow をそのまま呼んでいるので、結果は正しいが遅い。
        //       ヒント：「ある会員IDが有効かどうか」を、毎回リストの先頭から探さずに調べる方法はないか。
        return findSlow(orders, activeMemberIds);
    }
}
