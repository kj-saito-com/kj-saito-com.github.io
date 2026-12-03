package com.example.objmem.day1;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習1：注文一覧から、割引対象の注文を抜き出す。
 */
public class DiscountSelector {

    /** この金額（円）以上の注文が、割引対象になる */
    private static final int DISCOUNT_MIN_AMOUNT = 5000;

    /**
     * orders のうち、割引対象（金額が 5,000円以上）の注文だけを、元の順番のまま入れたリストを返す。
     *
     * <p>条件：
     * <ul>
     *   <li>渡された orders は変えない（件数も、中身も、順番も）</li>
     *   <li>あとで orders に足し引きしても、返したリストは変わらない（逆も同じ）</li>
     *   <li>リストに入れる注文は、元と同じ注文にする（注文は複製しない）</li>
     * </ul>
     */
    public List<Order> selectTargets(List<Order> orders) {
        // 新しいリストを作り、割引対象だけを入れる。orders には足し引きしない
        List<Order> targets = new ArrayList<>();
        for (Order order : orders) {
            if (order.getAmount() >= DISCOUNT_MIN_AMOUNT) {
                targets.add(order);
            }
        }
        return targets;
    }
}
