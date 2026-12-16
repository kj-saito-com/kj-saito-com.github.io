package rental.listener;

import rental.FrontDesk;
import rental.Reservation;

/** 受付スタッフへの通知。 */
public class FrontDeskNotifier implements ReservationListener {
    // 受付スタッフに知らせる部品
    private final FrontDesk frontDesk;

    public FrontDeskNotifier(FrontDesk frontDesk) {
        this.frontDesk = frontDesk;
    }

    // 確定：受付スタッフに、確定を知らせる
    @Override
    public void confirmed(Reservation r) {
        frontDesk.notifyConfirmed(r);
    }

    // 取消：受付スタッフに、取消を知らせる
    @Override
    public void cancelled(Reservation r) {
        frontDesk.notifyCancelled(r);
    }
}
