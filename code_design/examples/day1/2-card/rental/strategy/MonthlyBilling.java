package rental.strategy;

import rental.BillingLedger;
import rental.Reservation;

/** 月次請求の処理。 */
public class MonthlyBilling implements Payment {
    private final BillingLedger billing;

    public MonthlyBilling(BillingLedger billing) {
        this.billing = billing;
    }

    @Override
    public void onConfirm(Reservation r) {
        billing.add(r.customer(), r.id(), r.price());
    }

    @Override
    public void onCancel(Reservation r, int cancelFee) {
        billing.remove(r.id());
        if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
    }

    @Override
    public void onExtend(Reservation r, int extraPrice) {
        billing.add(r.customer(), r.id(), extraPrice);
    }
}
