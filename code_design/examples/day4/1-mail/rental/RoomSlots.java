package rental;

/** 部屋の空き枠。 */
public interface RoomSlots {
    // 予約が押さえていた枠を空ける
    void release(Reservation r);
}
