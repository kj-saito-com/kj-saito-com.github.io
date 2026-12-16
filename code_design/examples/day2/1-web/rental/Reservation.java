package rental;

import java.time.LocalDate;

/** 会議室の予約。この回で使う項目だけを持つ。 */
public class Reservation {
    private final Room room;
    private final Customer customer;
    private final TimeSlot slot;
    private final PaymentMethod paymentMethod;
    private final int price;
    private final LocalDate freeCancelUntil;
    private final ReservationStatus status;

    public Reservation(
            Room room,
            Customer customer,
            TimeSlot slot,
            PaymentMethod paymentMethod,
            int price,
            LocalDate freeCancelUntil,
            ReservationStatus status) {
        this.room = room;
        this.customer = customer;
        this.slot = slot;
        this.paymentMethod = paymentMethod;
        this.price = price;
        this.freeCancelUntil = freeCancelUntil;
        this.status = status;
    }

    public Room room() { return room; }
    public Customer customer() { return customer; }
    public TimeSlot slot() { return slot; }
    public PaymentMethod paymentMethod() { return paymentMethod; }
    public int price() { return price; }
    public LocalDate freeCancelUntil() { return freeCancelUntil; }
    public ReservationStatus status() { return status; }
}
