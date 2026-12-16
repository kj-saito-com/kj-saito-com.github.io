package rental;

/** 清掃を手配する部品。 */
public interface CleaningService {
    // 予約の利用が終わったあとの清掃を、手配する
    void arrange(Reservation r);

    // 手配した清掃を、取り消す
    void cancelFor(Reservation r);
}
