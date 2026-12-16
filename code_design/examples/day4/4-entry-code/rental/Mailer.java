package rental;

/** お客さんへのメールを送る部品。 */
public interface Mailer {
    // 足す（引数 entryCode）
    // 確定のメールを送る。入室用の暗証番号も載せる
    void sendConfirmed(Reservation r, String entryCode);

    // 取消のメールを送る
    void sendCancelled(Reservation r);
}
