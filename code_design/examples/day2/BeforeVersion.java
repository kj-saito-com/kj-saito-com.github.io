// Day 2 の本文に載せる「今のコード」。Day 1 のお急ぎ便の改定を、部品に任せる形（Strategy）で入れたもの。
// 本文のコードブロックは、このファイルの一部と同じであることを CI で確かめる（.github/code-design-check/check_day2.py）。
import java.util.List;

enum ShippingMethod { STANDARD, EXPRESS, STORE_PICKUP }

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}

interface ShippingFeeCalculator {
    int feeFor(Order order);
}

class StandardShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return order.subtotal() >= 5_000 ? 0 : 600;
    }
}

class ExpressShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return order.weightGrams() <= 2_000 ? 900 : 1_400;
    }
}

class StorePickup implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 0;
    }
}

class ShippingFeeCalculators {
    static ShippingFeeCalculator forMethod(ShippingMethod method) {
        return switch (method) {
            case STANDARD -> new StandardShipping();
            case EXPRESS -> new ExpressShipping();
            case STORE_PICKUP -> new StorePickup();
        };
    }
}

class OrderService {
    int totalPrice(Order order, ShippingFeeCalculator calculator) {
        return order.subtotal() + calculator.feeFor(order);
    }
}

class CartPage {
    int shippingFee(Order order) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod());
        return calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod());
        return orderService.totalPrice(order, calculator);
    }
}

public class BeforeVersion {
    public static void main(String[] args) {
        var cart = new CartPage();
        var checkout = new Checkout();
        for (Order order : Examples.ORDERS) {
            System.out.println(Examples.line("固定 5000円", order, cart.shippingFee(order), checkout.confirm(order)));
        }
    }
}

class Examples {
    static final List<Order> ORDERS = List.of(
            new Order(ShippingMethod.STANDARD, 3_800, 1_200),
            new Order(ShippingMethod.STANDARD, 4_000, 1_200),
            new Order(ShippingMethod.STANDARD, 5_000, 1_200),
            new Order(ShippingMethod.EXPRESS, 3_000, 2_000),
            new Order(ShippingMethod.EXPRESS, 3_000, 2_500),
            new Order(ShippingMethod.STORE_PICKUP, 2_000, 800));

    static String line(String setting, Order order, int cartFee, int total) {
        return setting + " " + order.shippingMethod() + " " + order.subtotal() + "円 " + order.weightGrams()
                + "g: カートの送料 " + cartFee + "円 / 確定の送料 " + (total - order.subtotal()) + "円";
    }
}
