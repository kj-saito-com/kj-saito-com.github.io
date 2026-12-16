package rental;

/** 拠点の受付スタッフに知らせる部品。 */
public interface FrontDesk {
    // 予約が確定したことを知らせる
    void notifyConfirmed(Reservation r);

    // 予約が取り消されたことを知らせる
    void notifyCancelled(Reservation r);
}
