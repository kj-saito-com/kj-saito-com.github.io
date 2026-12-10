// Day 1 の発展「期間限定の送料無料を足すなら」に載せる、switch の形に足した場合。
// 本文のコードブロックは、このファイルの一部と同じであることを CI で確かめる。
// 4つの形が、同じ日付・同じ注文で同じ送料になることも、CI で確かめる（.github/code-design-check/check_day1.py）。
import java.time.Clock;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.List;

enum ShippingMethod { STANDARD, EXPRESS, STORE_PICKUP }

record Order(ShippingMethod shippingMethod, int subtotal, int weightGrams) {}

class FreeShippingCampaign {
    static final LocalDate START = LocalDate.of(2026, 12, 1);
    static final LocalDate END = LocalDate.of(2026, 12, 7);

    static boolean isActive(LocalDate today) {
        return !today.isBefore(START) && !today.isAfter(END);
    }
}

class OrderService {
    int totalPrice(Order order, LocalDate today) {
        int shippingFee = switch (order.shippingMethod()) {
            case STANDARD -> order.subtotal() >= 5_000 ? 0 : 600;
            case EXPRESS -> FreeShippingCampaign.isActive(today) ? 0 : 1_000;
            case STORE_PICKUP -> 0;
        };
        return order.subtotal() + shippingFee;
    }
}

class Checkout {
    private final OrderService orderService = new OrderService();
    private final Clock clock;

    Checkout(Clock clock) {
        this.clock = clock;
    }

    int confirm(Order order) {
        return orderService.totalPrice(order, LocalDate.now(clock));
    }
}

public class CampaignSwitch {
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
