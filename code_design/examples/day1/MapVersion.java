// Day 1 の「もっと知りたい人へ」に載せる、部品を選ぶ処理を switch なしで（Map で）書いた形。ほかは StrategyVersion と同じ。
// 同じ注文の例で SwitchVersion と同じ送料になることを、CI で確かめる（.github/code-design-check/check_day1.py）。
import java.util.EnumSet;
import java.util.List;
import java.util.Map;

enum ShippingMethod { STANDARD, EXPRESS, STORE_PICKUP }

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}

interface ShippingFeeCalculator {
    int feeFor(Order order);
}

class ExpressShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 1_000;
    }
}

class StandardShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return order.subtotal() >= 5_000 ? 0 : 600;
    }
}

class StorePickup implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 0;
    }
}

class ShippingFeeCalculators {
    private static final Map<ShippingMethod, ShippingFeeCalculator> CALCULATORS = Map.of(
            ShippingMethod.STANDARD, new StandardShipping(),
            ShippingMethod.EXPRESS, new ExpressShipping(),
            ShippingMethod.STORE_PICKUP, new StorePickup());

    static {
        if (!CALCULATORS.keySet().equals(EnumSet.allOf(ShippingMethod.class))) {
            throw new IllegalStateException("送料の部品が決まっていない配送方法があります");
        }
    }

    static ShippingFeeCalculator forMethod(ShippingMethod method) {
        return CALCULATORS.get(method);
    }
}

class OrderService {
    int totalPrice(Order order, ShippingFeeCalculator calculator) {
        return order.subtotal() + calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order) {
        ShippingFeeCalculator calculator = ShippingFeeCalculators.forMethod(order.shippingMethod());
        return orderService.totalPrice(order, calculator);
    }
}

public class MapVersion {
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
