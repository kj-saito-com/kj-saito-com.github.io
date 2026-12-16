package rental.listener;

import rental.CleaningService;
import rental.Reservation;

/** 清掃の手配。 */
public class CleaningArranger implements ReservationListener {
    // 清掃を手配する部品
    private final CleaningService cleaning;

    public CleaningArranger(CleaningService cleaning) {
        this.cleaning = cleaning;
    }

    // 確定：清掃を手配する
    @Override
    public void confirmed(Reservation r) {
        cleaning.arrange(r);
    }

    // 取消：清掃の手配を取り消す
    @Override
    public void cancelled(Reservation r) {
        cleaning.cancelFor(r);
    }
}
