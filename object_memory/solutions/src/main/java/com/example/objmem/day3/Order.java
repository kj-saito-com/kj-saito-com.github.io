package com.example.objmem.day3;

import java.util.ArrayList;
import java.util.List;

/**
 * 演習1：注文1件。明細は、addItem を使ったときだけ増える。
 */
public class Order {

    private final String orderId;
    private final List<OrderItem> items;

    /**
     * 注文を作る。あとで、渡した側が items に足し引きしても、この注文の明細は変わらない。
     *
     * @param orderId 注文番号
     * @param items   明細（null は渡さない。null の要素も入れない）
     */
    public Order(String orderId, List<OrderItem> items) {
        this.orderId = orderId;
        this.items = new ArrayList<>(items);   // 自分専用のリストに入れ直す。addItem で足せるように ArrayList にする
    }

    public String getOrderId() {
        return orderId;
    }

    /**
     * 明細を1行足す。
     *
     * @param item 足す明細（null は渡さない）
     */
    public void addItem(OrderItem item) {
        items.add(item);
    }

    /**
     * 明細の一覧を返す。
     *
     * <p>条件：
     * <ul>
     *   <li>返したリストに、足し引きや入れ替え（add・remove・set）をしようとすると、例外（UnsupportedOperationException）になる</li>
     *   <li>返したリストは、呼び出したときの明細のまま。あとで addItem しても変わらない</li>
     * </ul>
     */
    public List<OrderItem> getItems() {
        return List.copyOf(items);   // 変更できない、別のリストを返す
    }
}
