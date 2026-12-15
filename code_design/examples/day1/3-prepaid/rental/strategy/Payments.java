package rental.strategy;

import rental.PaymentMethod;

/** 予約に記録した支払い方法から、使う部品を選ぶ。 */
public class Payments {
    private final Payment monthlyBilling;
    private final Payment card;
    // 足す
    private final Payment prepaid;

    // 足す（引数 prepaid）
    public Payments(Payment monthlyBilling, Payment card, Payment prepaid) {
        this.monthlyBilling = monthlyBilling;
        this.card = card;
        // 足す
        this.prepaid = prepaid;
    }

    public Payment forMethod(PaymentMethod method) {
        return switch (method) {
            case MONTHLY_BILLING -> monthlyBilling;
            case CARD -> card;
            // 足す
            case PREPAID -> prepaid;
        };
    }
}
