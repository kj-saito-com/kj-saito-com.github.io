package rental.strategy;

import rental.PaymentMethod;

/** 予約に記録した支払い方法から、使う部品を選ぶ。 */
public class Payments {
    private final Payment monthlyBilling;
    private final Payment card;

    public Payments(Payment monthlyBilling, Payment card) {
        this.monthlyBilling = monthlyBilling;
        this.card = card;
    }

    public Payment forMethod(PaymentMethod method) {
        return switch (method) {
            case MONTHLY_BILLING -> monthlyBilling;
            case CARD -> card;
        };
    }
}
