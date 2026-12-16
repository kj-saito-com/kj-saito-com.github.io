package rental;

import java.util.ArrayList;
import java.util.List;

/** 確定・取消のあとの処理が、失敗したことの記録。 */
public class FailureLog {
    /** 記録の1件。what は、失敗した処理の名前 */
    public record Entry(String what, String reservationId, RuntimeException cause) {
    }

    private final List<Entry> entries = new ArrayList<>();

    public void record(String what, Reservation r, RuntimeException cause) {
        entries.add(new Entry(what, r.id(), cause));
    }

    public List<Entry> entries() { return List.copyOf(entries); }
}
