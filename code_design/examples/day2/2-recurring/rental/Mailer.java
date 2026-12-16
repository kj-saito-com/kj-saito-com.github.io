package rental;

import java.util.List;

/** お客さんへのメールを送る部品。 */
public interface Mailer {
    // 予約受付のメールを送る
    void sendReceipt(Reservation reservation);

    // 定期予約の予約受付のメールを、1通にまとめて送る。取れた予約と、埋まっていた枠を知らせる
    void sendRecurringReceipt(Customer customer, List<Reservation> created, List<TimeSlot> taken);
}
