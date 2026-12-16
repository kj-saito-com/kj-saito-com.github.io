package rental;

import java.time.LocalDate;
import java.time.LocalDateTime;

/** 会議室の予約。この回で使う項目だけを持つ。 */
public class Reservation {
    private final Room room;
    private final Customer customer;
    private final TimeSlot slot;
    private final PaymentMethod paymentMethod;
    private final int price;
    private final LocalDate freeCancelUntil;
    // 足す（失効の日時）
    private final LocalDateTime expiresAt;
    private final ReservationStatus status;

    public Reservation(
            Room room,
            Customer customer,
            TimeSlot slot,
            PaymentMethod paymentMethod,
            int price,
            LocalDate freeCancelUntil,
            // 足す
            LocalDateTime expiresAt,
            ReservationStatus status) {
        this.room = room;
        this.customer = customer;
        this.slot = slot;
        this.paymentMethod = paymentMethod;
        this.price = price;
        this.freeCancelUntil = freeCancelUntil;
        // 足す
        this.expiresAt = expiresAt;
        this.status = status;
    }

    public Room room() { return room; }
    public Customer customer() { return customer; }
    public TimeSlot slot() { return slot; }
    public PaymentMethod paymentMethod() { return paymentMethod; }
    public int price() { return price; }
    public LocalDate freeCancelUntil() { return freeCancelUntil; }
    // 足す
    public LocalDateTime expiresAt() { return expiresAt; }
    public ReservationStatus status() { return status; }
}
