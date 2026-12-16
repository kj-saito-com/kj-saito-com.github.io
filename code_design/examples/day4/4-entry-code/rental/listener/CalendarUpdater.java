package rental.listener;

import rental.Reservation;
import rental.SharedCalendar;

/** 社内の共有カレンダー。 */
public class CalendarUpdater implements ReservationListener {
    // 社内の共有カレンダーにつなぐ部品
    private final SharedCalendar calendar;

    public CalendarUpdater(SharedCalendar calendar) {
        this.calendar = calendar;
    }

    // 確定：カレンダーに載せる
    @Override
    public void confirmed(Reservation r) {
        calendar.add(r);
    }

    // 取消：カレンダーから消す
    @Override
    public void cancelled(Reservation r) {
        calendar.remove(r);
    }
}
