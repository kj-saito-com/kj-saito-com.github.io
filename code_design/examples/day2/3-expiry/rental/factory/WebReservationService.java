package rental.factory;

import rental.Customer;
import rental.Mailer;
import rental.PaymentMethod;
import rental.Reservation;
import rental.ReservationRepository;
import rental.Room;
import rental.SlotTakenException;
import rental.TimeSlot;

/** Web からの予約の受付。 */
public class WebReservationService {
    // 予約の保存先
    private final ReservationRepository reservations;
    // 予約を組み立てる部品
    private final ReservationFactory factory;
    // メールを送る部品
    private final Mailer mailer;

    public WebReservationService(
            ReservationRepository reservations, ReservationFactory factory, Mailer mailer) {
        this.reservations = reservations;
        this.factory = factory;
        this.mailer = mailer;
    }

    // 予約を1件、受け付ける
    public Reservation reserve(
            Room room, Customer customer,
            TimeSlot slot, PaymentMethod paymentMethod) {
        // 枠が埋まっていれば、例外を投げて止まる
        if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
        // 予約を組み立てる
        Reservation reservation = factory.create(room, customer, slot, paymentMethod);
        // 保存する
        reservations.save(reservation);
        // 予約受付のメールを送る
        mailer.sendReceipt(reservation);
        return reservation;
    }
}
