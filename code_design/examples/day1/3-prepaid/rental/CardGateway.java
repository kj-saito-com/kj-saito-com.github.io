package rental;

/** カード会社の API。 */
public interface CardGateway {
    /** カードに請求する。 */
    void charge(String reservationId, String cardToken, int amount);

    /** 請求した分から、amount 円を返金する。 */
    void refund(String reservationId, int amount);
}
