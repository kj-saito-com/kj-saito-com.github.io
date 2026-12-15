package rental;

import java.util.ArrayList;
import java.util.List;

/** 月次請求の明細。月末に、ここにある明細から請求書を作る。 */
public class BillingLedger {
    /** 明細の1行 */
    public record Line(Customer customer, String reservationId, int amount) {
    }

    private final List<Line> lines = new ArrayList<>();

    /** 明細を1行足す。 */
    public void add(Customer customer, String reservationId, int amount) {
        lines.add(new Line(customer, reservationId, amount));
    }

    /** その予約の明細を取り除く。 */
    public void remove(String reservationId) {
        lines.removeIf(line -> line.reservationId().equals(reservationId));
    }

    public List<Line> lines() { return List.copyOf(lines); }
}
