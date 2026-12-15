package rental.strategy;

import java.util.Map;

import rental.BillingLedger;
import rental.CardGateway;
import rental.PaymentMethod;
import rental.PrepaidLedger;

/** 部品を組み立てる場所。 */
public class AppSetup {
    // 部品を組み立てる
    // 足す（引数 prepaid）
    public static ReservationService create(BillingLedger billing, CardGateway cards, PrepaidLedger prepaid) {
        // 支払い方法と、その処理をする部品の対応
        return new ReservationService(Map.of(
                PaymentMethod.MONTHLY_BILLING, new MonthlyBilling(billing),
                PaymentMethod.CARD, new CardPayment(cards),
                // 足す（登録の1行）
                PaymentMethod.PREPAID, new PrepaidPayment(prepaid)));
    }
}
