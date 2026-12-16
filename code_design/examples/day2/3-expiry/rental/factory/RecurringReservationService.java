package rental.factory;

import java.util.ArrayList;
import java.util.List;

import rental.Customer;
import rental.Mailer;
import rental.PaymentMethod;
import rental.RecurringResult;
import rental.Reservation;
import rental.ReservationRepository;
import rental.Room;
import rental.TimeSlot;

/** 定期予約の受付。毎週の枠を、まとめて予約する。 */
public class RecurringReservationService {
    // 予約の保存先
    private final ReservationRepository reservations;
    // 予約を組み立てる部品
    private final ReservationFactory factory;
    // メールを送る部品
    private final Mailer mailer;

    public RecurringReservationService(
            ReservationRepository reservations, ReservationFactory factory, Mailer mailer) {
        this.reservations = reservations;
        this.factory = factory;
        this.mailer = mailer;
    }

    // 毎週の枠を、まとめて受け付ける
    public RecurringResult reserveWeekly(
            Room room, Customer customer,
            List<TimeSlot> slots, PaymentMethod paymentMethod) {
        // 取れた予約
        List<Reservation> created = new ArrayList<>();
        // 埋まっていた枠
        List<TimeSlot> taken = new ArrayList<>();
        for (TimeSlot slot : slots) {
            // 枠が埋まっている週は、記録して飛ばす
            if (reservations.existsOverlap(room, slot)) {
                taken.add(slot);
                continue;
            }
            // 予約を組み立てる
            Reservation reservation = factory.create(room, customer, slot, paymentMethod);
            created.add(reservation);
        }
        // 取れた予約を、まとめて保存する
        reservations.saveAll(created);
        // 予約受付のメールを、1通にまとめて送る
        mailer.sendRecurringReceipt(customer, created, taken);
        return new RecurringResult(created, taken);
    }
}
