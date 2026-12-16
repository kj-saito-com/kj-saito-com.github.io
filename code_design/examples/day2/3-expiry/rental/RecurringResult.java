package rental;

import java.util.List;

/** 定期予約の結果。created は取れた予約、taken は埋まっていて取れなかった枠。 */
public record RecurringResult(List<Reservation> created, List<TimeSlot> taken) {
}
