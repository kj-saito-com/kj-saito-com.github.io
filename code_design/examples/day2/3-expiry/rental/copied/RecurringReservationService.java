package rental.copied;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

import rental.Customer;
import rental.Mailer;
import rental.PaymentMethod;
import rental.PriceTable;
import rental.RecurringResult;
import rental.Reservation;
import rental.ReservationRepository;
import rental.ReservationStatus;
import rental.Room;
import rental.TimeSlot;

/** 定期予約の受付。毎週の枠を、まとめて予約する。 */
public class RecurringReservationService {
    // 予約の保存先
    private final ReservationRepository reservations;
    // 料金表
    private final PriceTable priceTable;
    // メールを送る部品
    private final Mailer mailer;

    public RecurringReservationService(
            ReservationRepository reservations, PriceTable priceTable, Mailer mailer) {
        this.reservations = reservations;
        this.priceTable = priceTable;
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
            // 料金は、料金表から決める
            int price = priceTable.priceFor(room, slot);
            // 無料で取り消せる期限は、利用日の何日か前（日数は、部屋ごとに決まっている）
            LocalDate freeCancelUntil = slot.date().minusDays(room.freeCancelDays());
            // 仮予約として組み立てる。支払い方法も記録する
            Reservation reservation = new Reservation(
                    room,
                    customer,
                    slot,
                    paymentMethod,
                    price,
                    freeCancelUntil,
                    // 足す（失効の日時は、受付の日時の3日後）
                    LocalDateTime.now().plusDays(3),
                    ReservationStatus.TENTATIVE);
            created.add(reservation);
        }
        // 取れた予約を、まとめて保存する
        reservations.saveAll(created);
        // 予約受付のメールを、1通にまとめて送る
        mailer.sendRecurringReceipt(customer, created, taken);
        return new RecurringResult(created, taken);
    }
}
