package rental;

/** 予約の保存先。 */
public interface ReservationRepository {
    // 予約を保存する。保存できなければ、例外を投げる。戻ってきたら、保存できている
    void save(Reservation r);
}
