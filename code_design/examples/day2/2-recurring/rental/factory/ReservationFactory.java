package rental.factory;

import java.time.LocalDate;

import rental.Customer;
import rental.PaymentMethod;
import rental.PriceTable;
import rental.Reservation;
import rental.ReservationStatus;
import rental.Room;
import rental.TimeSlot;

/** 仮予約の組み立て。Web と定期予約の、両方から使う。 */
public class ReservationFactory {
    // 料金表
    private final PriceTable priceTable;

    public ReservationFactory(PriceTable priceTable) {
        this.priceTable = priceTable;
    }

    // 予約を組み立てて返す。保存とメールは、しない
    public Reservation create(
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
                ReservationStatus.TENTATIVE);
    }
}
