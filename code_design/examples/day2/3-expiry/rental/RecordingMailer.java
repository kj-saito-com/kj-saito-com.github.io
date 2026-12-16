package rental;

import java.util.ArrayList;
import java.util.List;

/** 送ったメールを記録するだけの部品。結果を確かめるときに使う。 */
public class RecordingMailer implements Mailer {
    private final List<String> sent = new ArrayList<>();

    @Override
    public void sendReceipt(Reservation reservation) {
        sent.add("予約受付 " + reservation.customer().name() + " " + reservation.slot().date());
    }

    @Override
    public void sendRecurringReceipt(Customer customer, List<Reservation> created, List<TimeSlot> taken) {
        sent.add("定期予約の受付 " + customer.name()
                + " 取れた日" + created.stream().map(r -> r.slot().date()).toList()
                + " 埋まっていた日" + taken.stream().map(TimeSlot::date).toList());
    }

    public List<String> sent() {
        return List.copyOf(sent);
    }
}
