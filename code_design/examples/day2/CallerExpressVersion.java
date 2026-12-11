// Day 2 の4節の答え（案A）：お急ぎ便の重さの境目も設定できるようにしたもの。
// 本文のコードブロックは、このファイルの一部と同じであることを CI で確かめる（.github/code-design-check/check_day2.py）。
// 例の注文と設定で、もう一方の案と同じ送料になり、カートの送料と確定の送料がそろうことも確かめる。
import java.util.List;

enum ShippingMethod { STANDARD, EXPRESS, STORE_PICKUP }

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}

// 管理画面で保存した設定。取り出し方（保存先から読む処理）は、この教材では扱わない
record ShopSettings(int freeShippingThreshold, int expressWeightLimitGrams) {}

interface ShippingFeeCalculator {
    int feeFor(Order order);
}

class StandardShipping implements ShippingFeeCalculator {
    private final int freeShippingThreshold;

    StandardShipping(int freeShippingThreshold) {
        this.freeShippingThreshold = freeShippingThreshold;
    }

    @Override
    public int feeFor(Order order) {
        return order.subtotal() >= freeShippingThreshold ? 0 : 600;
    }
}

class ExpressShipping implements ShippingFeeCalculator {
    private final int weightLimitGrams;

    ExpressShipping(int weightLimitGrams) {
        this.weightLimitGrams = weightLimitGrams;
    }

    @Override
    public int feeFor(Order order) {
        return order.weightGrams() <= weightLimitGrams ? 900 : 1_400;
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
            case STANDARD -> throw new IllegalArgumentException("通常便は、送料無料ラインを渡して作る");
            case EXPRESS -> throw new IllegalArgumentException("お急ぎ便は、重さの境目を渡して作る");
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
    int shippingFee(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = switch (order.shippingMethod()) {
            case STANDARD -> new StandardShipping(settings.freeShippingThreshold());
            case EXPRESS -> new ExpressShipping(settings.expressWeightLimitGrams());
            case STORE_PICKUP -> ShippingFeeCalculators.forMethod(order.shippingMethod());
        };
        return calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();

    int confirm(Order order, ShopSettings settings) {
        ShippingFeeCalculator calculator = switch (order.shippingMethod()) {
            case STANDARD -> new StandardShipping(settings.freeShippingThreshold());
            case EXPRESS -> new ExpressShipping(settings.expressWeightLimitGrams());
            case STORE_PICKUP -> ShippingFeeCalculators.forMethod(order.shippingMethod());
        };
        return orderService.totalPrice(order, calculator);
    }
}

public class CallerExpressVersion {
    public static void main(String[] args) {
        var cart = new CartPage();
        var checkout = new Checkout();
        for (ShopSettings settings : List.of(new ShopSettings(5_000, 2_000), new ShopSettings(5_000, 3_000), new ShopSettings(4_000, 3_000))) {
            for (Order order : Examples.ORDERS) {
                System.out.println(Examples.line(Examples.setting(settings), order,
                        cart.shippingFee(order, settings), checkout.confirm(order, settings)));
            }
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

    static String setting(ShopSettings settings) {
        return "設定 " + settings.freeShippingThreshold() + "円・" + settings.expressWeightLimitGrams() + "g";
    }
}
