package rental;

import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;

/** 会議室の予約。料金は、予約したときの金額のまま変わらない。延長の追加料金は、別に記録する。 */
public class Reservation {
    private final String id;
    private final Customer customer;
    private final PaymentMethod paymentMethod;
    private final int price;
    private final List<Integer> extraCharges = new ArrayList<>();
    private LocalTime end;
    private ReservationStatus status = ReservationStatus.TENTATIVE;

    public Reservation(String id, Customer customer, PaymentMethod paymentMethod, int price, LocalTime end) {
        this.id = id;
        this.customer = customer;
        this.paymentMethod = paymentMethod;
        this.price = price;
        this.end = end;
    }

    public String id() { return id; }
    public Customer customer() { return customer; }
    public PaymentMethod paymentMethod() { return paymentMethod; }
    public int price() { return price; }
    public LocalTime end() { return end; }
    public ReservationStatus status() { return status; }
    public List<Integer> extraCharges() { return List.copyOf(extraCharges); }

    public void setEnd(LocalTime end) { this.end = end; }
    public void setStatus(ReservationStatus status) { this.status = status; }
    public void addExtraCharge(int extraPrice) { extraCharges.add(extraPrice); }
}
