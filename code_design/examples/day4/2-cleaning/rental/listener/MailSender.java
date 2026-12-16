package rental.listener;

import rental.Mailer;
import rental.Reservation;

/** お客さんへのメール。 */
public class MailSender implements ReservationListener {
    // メールを送る部品
    private final Mailer mailer;

    public MailSender(Mailer mailer) {
        this.mailer = mailer;
    }

    // 確定：確定のメールを送る
    @Override
    public void confirmed(Reservation r) {
        mailer.sendConfirmed(r);
    }

    // 取消：取消のメールを送る
    @Override
    public void cancelled(Reservation r) {
        mailer.sendCancelled(r);
    }
}
