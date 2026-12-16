package rental;

/** 予約の保存先。確定・取消の操作は、ここから読み出した予約で始める（読み出すところは、この回では省く）。 */
public interface ReservationRepository {
    // 予約を保存する。保存できなければ、例外を投げ、保存先の予約は前のまま。戻ってきたら、保存できている
    void save(Reservation r);
}
