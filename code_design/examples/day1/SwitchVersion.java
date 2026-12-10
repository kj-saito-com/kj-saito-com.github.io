// Day 1 の本文に載せる「switch のまま」の形。本文のコードブロックは、このファイルの一部と同じであることを CI で確かめる。
// 同じ注文の例で StrategyVersion と同じ送料になることも、CI で確かめる（.github/code-design-check/check_day1.py）。
import java.util.List;

enum ShippingMethod { STANDARD, EXPRESS, STORE_PICKUP }

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}

class OrderService {
    int totalPrice(Order order) {
        int shippingFee = switch (order.shippingMethod()) {
            case STANDARD -> order.subtotal() >= 5_000 ? 0 : 600;
            case EXPRESS -> 1_000;
            case STORE_PICKUP -> 0;
        };
        return order.subtotal() + shippingFee;
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order) {
        return orderService.totalPrice(order);
    }
}

public class SwitchVersion {
    public static void main(String[] args) {
        var checkout = new Checkout();
        for (Order order : Examples.ORDERS) {
            int total = checkout.confirm(order);
            System.out.println(Examples.line(order, total));
        }
    }
}

class Examples {
    static final List<Order> ORDERS = List.of(
            new Order(ShippingMethod.STANDARD, 4_800, 1_200),
            new Order(ShippingMethod.STANDARD, 5_000, 1_200),
            new Order(ShippingMethod.EXPRESS, 3_000, 2_000),
            new Order(ShippingMethod.EXPRESS, 3_000, 2_500),
            new Order(ShippingMethod.STORE_PICKUP, 2_000, 800));

    static String line(Order order, int total) {
        return order.shippingMethod() + " " + order.subtotal() + "円 " + order.weightGrams()
                + "g: 送料 " + (total - order.subtotal()) + "円 / 合計 " + total + "円";
    }
}
