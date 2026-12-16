package rental;

import java.util.ArrayList;
import java.util.List;

/** 予約の保存先。ここでは、メモリにためる。この回には取消がないので、保存した予約は、どれも枠を押さえている。 */
public class ReservationRepository {
    private final List<Reservation> saved = new ArrayList<>();

    // 同じ部屋（名前で見分ける）で、時間の重なる予約があるか
    public boolean existsOverlap(Room room, TimeSlot slot) {
        return saved.stream().anyMatch(r -> r.room().name().equals(room.name()) && r.slot().overlaps(slot));
    }

    public void save(Reservation reservation) {
        saved.add(reservation);
    }

    public void saveAll(List<Reservation> reservations) {
        saved.addAll(reservations);
    }

    public List<Reservation> all() {
        return List.copyOf(saved);
    }
}
