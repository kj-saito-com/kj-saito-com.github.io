package rental;

/** 予約したい枠が、すでに埋まっていることを知らせる例外。 */
public class SlotTakenException extends RuntimeException {
    public SlotTakenException(TimeSlot slot) {
        super("この枠は埋まっています：" + slot);
    }
}
