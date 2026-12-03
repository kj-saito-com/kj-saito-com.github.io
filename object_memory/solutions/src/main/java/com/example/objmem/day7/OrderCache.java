package com.example.objmem.day7;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 編集中の注文を取っておくキャッシュ。アプリに1つだけ作り、すべての画面で使う。
 *
 * <p>条件：
 * <ul>
 *   <li>show は、編集画面を開いたときの内容を返す。そのあとで注文を編集しても変わらない</li>
 *   <li>キャッシュに入れるものは、不変にする</li>
 *   <li>編集画面を閉じたら、その注文はキャッシュに残らない。ほかの編集中の注文は残る</li>
 *   <li>同じ注文の編集画面は、同時に1つしか開かないものとする</li>
 * </ul>
 */
public class OrderCache {

    private static final OrderCache INSTANCE = new OrderCache();

    private final Map<String, OrderSnapshot> orders = new ConcurrentHashMap<>();   // 注文番号 → 注文の写し

    private OrderCache() {
    }

    /** アプリに1つだけの OrderCache を返す。 */
    public static OrderCache getInstance() {
        return INSTANCE;
    }

    /** 編集中の注文の、今の内容を写し取って、取っておく。 */
    public void put(Order order) {
        orders.put(order.getOrderId(), OrderSnapshot.of(order));
    }

    /** 編集を終えた注文を取り除く。 */
    public void remove(String orderId) {
        orders.remove(orderId);
    }

    /** 編集中の注文の内容を、一覧画面に出す形で返す。 */
    public String show(String orderId) {
        OrderSnapshot order = orders.get(orderId);
        return order == null ? "編集中ではありません" : order.toString();
    }

    /** 取っておいている注文の件数を返す。 */
    public int size() {
        return orders.size();
    }
}
