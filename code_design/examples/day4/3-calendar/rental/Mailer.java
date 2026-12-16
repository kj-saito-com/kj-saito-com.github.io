package rental;

/** お客さんへのメールを送る部品。 */
public interface Mailer {
    // 確定のメールを送る
    void sendConfirmed(Reservation r);

    // 取消のメールを送る
    void sendCancelled(Reservation r);
}
