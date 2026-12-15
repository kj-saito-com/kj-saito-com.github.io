package rental;

/** 支払い方法。予約の受付のときに選び、予約に記録する。 */
public enum PaymentMethod {
    // 月次請求：1か月分をまとめて請求する
    MONTHLY_BILLING,
    // カード：操作のたびに、カードに請求する
    CARD,
    // 前払い：先に入金した残高から払う
    PREPAID
}
