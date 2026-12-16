package rental.listener;

import rental.KeyService;
import rental.Mailer;
import rental.Reservation;

/** お客さんへのメール。確定のときは、暗証番号を発行してから送る。 */
public class MailSender implements ReservationListener {
    // メールを送る部品
    private final Mailer mailer;
    // 足す
    // 鍵のサービスにつなぐ部品
    private final KeyService keys;

    public MailSender(
            Mailer mailer,
            // 足す
            KeyService keys) {
        this.mailer = mailer;
        // 足す
        this.keys = keys;
    }

    // 直す（発行とメールを、一つのまとまりにする）
    @Override
    public void confirmed(Reservation r) {
        // 確定：入室用の暗証番号を発行する
        String entryCode = keys.issueCode(r);
        // 確定：暗証番号を載せて、確定のメールを送る
        mailer.sendConfirmed(r, entryCode);
    }

    // 取消：取消のメールを送る
    @Override
    public void cancelled(Reservation r) {
        mailer.sendCancelled(r);
    }
}
