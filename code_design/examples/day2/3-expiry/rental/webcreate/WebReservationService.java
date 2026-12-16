package rental.webcreate;

import java.time.LocalDate;
import java.time.LocalDateTime;

import rental.Customer;
import rental.Mailer;
import rental.PaymentMethod;
import rental.PriceTable;
import rental.Reservation;
import rental.ReservationRepository;
import rental.ReservationStatus;
import rental.Room;
import rental.SlotTakenException;
import rental.TimeSlot;

/** Web からの予約の受付。 */
public class WebReservationService {
    // 予約の保存先
    private final ReservationRepository reservations;
    // 料金表
    private final PriceTable priceTable;
    // メールを送る部品
    private final Mailer mailer;

    public WebReservationService(
            ReservationRepository reservations, PriceTable priceTable, Mailer mailer) {
        this.reservations = reservations;
        this.priceTable = priceTable;
        this.mailer = mailer;
    }

    // 予約を1件、受け付ける
    public Reservation reserve(
            Room room, Customer customer,
            TimeSlot slot, PaymentMethod paymentMethod) {
        // 枠が埋まっていれば、例外を投げて止まる
        if (reservations.existsOverlap(room, slot)) throw new SlotTakenException(slot);
        // 予約を組み立てる
        Reservation reservation = buildTentative(room, customer, slot, paymentMethod);
        // 保存する
        reservations.save(reservation);
        // 予約受付のメールを送る
        mailer.sendReceipt(reservation);
        return reservation;
    }

    // 予約を組み立てて返す。保存とメールは、しない
    public Reservation buildTentative(
            Room room, Customer customer,
            TimeSlot slot, PaymentMethod paymentMethod) {
        // 料金は、料金表から決める
        int price = priceTable.priceFor(room, slot);
        // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
        LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
        // 仮予約として組み立てる。支払い方法も記録する
        return new Reservation(
                room,
                customer,
                slot,
                paymentMethod,
                price,
                freeCancelUntil,
                // 足す（失効の日時は、受付の日時の3日後）
                LocalDateTime.now().plusDays(3),
                ReservationStatus.TENTATIVE);
    }
}
