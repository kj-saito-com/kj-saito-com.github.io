package rental;

import java.time.Duration;
import java.time.LocalDate;
import java.time.LocalTime;

/** 予約する枠（利用日と、開始・終了の時刻）。 */
public record TimeSlot(LocalDate date, LocalTime start, LocalTime end) {
    // 枠の長さ（分）
    public int minutes() {
        return (int) Duration.between(start, end).toMinutes();
    }

    // ほかの枠と、時間が重なっているか
    public boolean overlaps(TimeSlot other) {
        return date.equals(other.date) && start.isBefore(other.end) && other.start.isBefore(end);
    }
}
