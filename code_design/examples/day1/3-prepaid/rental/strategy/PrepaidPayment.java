package rental.strategy;

import rental.PrepaidLedger;
import rental.Reservation;

/** 前払いの処理。 */
public class PrepaidPayment implements Payment {
    private final PrepaidLedger prepaid;

    public PrepaidPayment(PrepaidLedger prepaid) {
        this.prepaid = prepaid;
    }

    @Override
    public void onConfirm(Reservation r) {
        prepaid.withdraw(r.customer(), r.price());
    }

    @Override
    public void onCancel(Reservation r, int cancelFee) {
        prepaid.deposit(r.customer(), r.price() - cancelFee);
    }

    @Override
    public void onExtend(Reservation r, int extraPrice) {
        prepaid.withdraw(r.customer(), extraPrice);
    }
}
