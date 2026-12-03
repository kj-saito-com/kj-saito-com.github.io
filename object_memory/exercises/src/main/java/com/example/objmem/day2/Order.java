package com.example.objmem.day2;

import java.util.List;
import java.util.Objects;

/**
 * 注文1件。番号は、登録したときに付く。まだ登録していない新規の注文では、番号が null になる。
 */
public class Order {

    private final OrderId orderId;
    private final List<OrderItem> items;

    /**
     * @param orderId 注文番号（まだ登録していない新規の注文は null）
     * @param items   明細（null は渡さない）
     */
    public Order(OrderId orderId, List<OrderItem> items) {
        this.orderId = orderId;
        this.items = items;
    }

    public OrderId getOrderId() {
        return orderId;
    }

    public List<OrderItem> getItems() {
        return items;
    }

    /**
     * 同じ注文なら true を返す。
     *
     * <p>条件：
     * <ul>
     *   <li>注文番号が同じなら、明細が違っても同じ注文</li>
     *   <li>注文番号が違えば、明細が同じでも別の注文</li>
     *   <li>番号がまだない注文は、自分自身とだけ同じ（番号がない注文どうしは、明細が同じでも別の注文）</li>
     * </ul>
     */
    @Override
    public boolean equals(Object o) {
        // TODO: 演習2 実装する前の問いに答えてから、上の条件を満たすように直す（下の hashCode も直す）
        return o instanceof Order other
                && Objects.equals(orderId, other.orderId)
                && items.equals(other.items);
    }

    @Override
    public int hashCode() {
        return Objects.hash(orderId, items);
    }

    @Override
    public String toString() {
        return (orderId == null ? "番号なし" : orderId.value()) + items;
    }
}
