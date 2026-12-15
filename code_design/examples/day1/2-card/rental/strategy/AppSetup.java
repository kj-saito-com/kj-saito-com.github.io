package rental.strategy;

import java.util.Map;

import rental.BillingLedger;
import rental.CardGateway;
import rental.PaymentMethod;

/** 部品を組み立てる場所。 */
public class AppSetup {
    // 部品を組み立てる
    public static ReservationService create(BillingLedger billing, CardGateway cards) {
        // 支払い方法と、その処理をする部品の対応
        return new ReservationService(Map.of(
                PaymentMethod.MONTHLY_BILLING, new MonthlyBilling(billing),
                PaymentMethod.CARD, new CardPayment(cards)));
    }
}
