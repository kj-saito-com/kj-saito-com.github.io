package rental;

/** 社内の共有カレンダーにつなぐ部品。 */
public interface SharedCalendar {
    // 予約を、カレンダーに載せる
    void add(Reservation r);

    // 予約を、カレンダーから消す
    void remove(Reservation r);
}
