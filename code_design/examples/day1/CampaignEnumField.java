// Day 1 の発展「期間限定の送料無料を足すなら」に載せる、enum に部品を持たせる形に足した場合（条件は Checkout に書く）。
// 本文のコードブロックは、このファイルの一部と同じであることを CI で確かめる。
// 4つの形が、同じ日付・同じ注文で同じ送料になることも、CI で確かめる（.github/code-design-check/check_day1.py）。
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;

enum ShippingMethod {
    STANDARD(new StandardShipping()),
    EXPRESS(new ExpressShipping()),
    STORE_PICKUP(new StorePickup());

    private final ShippingFeeCalculator calculator;

    ShippingMethod(ShippingFeeCalculator calculator) {
        this.calculator = calculator;
    }

    ShippingFeeCalculator calculator() {
        return calculator;
    }
}

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}

class FreeShippingCampaign {
    static final LocalDate START = LocalDate.of(2026, 12, 1);
    static final LocalDate END = LocalDate.of(2026, 12, 7);

    static boolean isActive(LocalDate today) {
        return !today.isBefore(START) && !today.isAfter(END);
    }
}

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
        return 1_000;
    }
}

class StorePickup implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 0;
    }
}

class FreeShipping implements ShippingFeeCalculator {
    @Override
    public int feeFor(Order order) {
        return 0;
    }
}

class OrderService {
    int totalPrice(Order order, ShippingFeeCalculator calculator) {
        return order.subtotal() + calculator.feeFor(order);
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();
    private final Clock clock;

    Checkout(Clock clock) {
        this.clock = clock;
    }

    int confirm(Order order) {
        ShippingMethod method = order.shippingMethod();
        ShippingFeeCalculator calculator =
                method == ShippingMethod.EXPRESS && FreeShippingCampaign.isActive(LocalDate.now(clock))
                        ? new FreeShipping()
                        : method.calculator();
        return orderService.totalPrice(order, calculator);
    }
}

public class CampaignEnumField {
    public static void main(String[] args) {
        ZoneId zone = ZoneId.of("Asia/Tokyo");
        for (LocalDate day : Examples.DAYS) {
            var checkout = new Checkout(Clock.fixed(day.atStartOfDay(zone).toInstant(), zone));
            for (Order order : Examples.ORDERS) {
                System.out.println(day + " " + Examples.line(order, checkout.confirm(order)));
            }
        }
    }
}

class Examples {
    static final List<LocalDate> DAYS = List.of(
            LocalDate.of(2026, 11, 30), LocalDate.of(2026, 12, 1),
            LocalDate.of(2026, 12, 7), LocalDate.of(2026, 12, 8));

    static final List<Order> ORDERS = List.of(
            new Order(ShippingMethod.STANDARD, 4_800, 1_200),
            new Order(ShippingMethod.EXPRESS, 3_000, 2_000),
            new Order(ShippingMethod.STORE_PICKUP, 2_000, 800));

    static String line(Order order, int total) {
        return order.shippingMethod() + " " + order.subtotal() + "円: 送料 "
                + (total - order.subtotal()) + "円 / 合計 " + total + "円";
    }
}
