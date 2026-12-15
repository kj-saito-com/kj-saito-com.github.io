package rental;

/** 支払いの処理。支払い方法は、月次請求だけ。 */
public class PaymentService {
    private final BillingLedger billing;   // 月次請求の明細

    public PaymentService(BillingLedger billing) {
        this.billing = billing;
    }

    public void onConfirm(Reservation r) {
        billing.add(r.customer(), r.id(), r.price());
    }

    public void onCancel(Reservation r, int cancelFee) {
        billing.remove(r.id());
        if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
    }

    public void onExtend(Reservation r, int extraPrice) {
        billing.add(r.customer(), r.id(), extraPrice);
    }
}
