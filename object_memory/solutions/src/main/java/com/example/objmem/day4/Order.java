package com.example.objmem.day4;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/**
 * 注文1件。
 */
public class Order {

    private final String orderId;
    private LocalDate deliveryDate;
    private final List<OrderItem> items;

    /**
     * 明細がまだない注文を作る。
     *
     * @param orderId      注文番号
     * @param deliveryDate 納品日
     */
    public Order(String orderId, LocalDate deliveryDate) {
        this.orderId = orderId;
        this.deliveryDate = deliveryDate;
        this.items = new ArrayList<>();
    }

    /**
     * other と同じ内容の、別の注文を作る（コピーコンストラクタ）。
     *
     * <p>条件：
     * <ul>
     *   <li>注文番号・納品日・明細（商品名・数量・包装の指定・順番）は、other と同じ</li>
     *   <li>そのあとで片方を変えても、もう片方は変わらない（明細の数量や包装の指定も）</li>
     * </ul>
     *
     * @param other 元の注文（null は渡さない）
     */
    public Order(Order other) {
        this.orderId = other.orderId;
        this.deliveryDate = other.deliveryDate;
        // リストも明細も変えられるので、どちらも別の実体にする
        this.items = new ArrayList<>();
        for (OrderItem item : other.items) {
            this.items.add(new OrderItem(item));
        }
    }

    public String getOrderId() {
        return orderId;
    }

    public LocalDate getDeliveryDate() {
        return deliveryDate;
    }

    public void setDeliveryDate(LocalDate deliveryDate) {
        this.deliveryDate = deliveryDate;
    }

    /**
     * 明細を1行足す。
     *
     * @param item 足す明細（null は渡さない）
     */
    public void addItem(OrderItem item) {
        items.add(item);
    }

    /** 明細の一覧を、変更できないリストで返す。 */
    public List<OrderItem> getItems() {
        return List.copyOf(items);
    }

    @Override
    public String toString() {
        return orderId + " 納品日" + deliveryDate + " " + items;
    }
}
