package rental;

/** お客さんへのメールを送る部品。 */
public interface Mailer {
    // 予約受付のメールを送る
    void sendReceipt(Reservation reservation);
}
