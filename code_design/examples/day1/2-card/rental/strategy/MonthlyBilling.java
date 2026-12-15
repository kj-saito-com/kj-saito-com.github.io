package rental.strategy;

import rental.BillingLedger;
import rental.Reservation;

/** 月次請求の処理。 */
public class MonthlyBilling implements Payment {
    // 月次請求の明細をためておく台帳
    private final BillingLedger billing;

    public MonthlyBilling(BillingLedger billing) {
        this.billing = billing;
    }

    // 確定：予約の料金を、明細に加える
    @Override
    public void onConfirm(Reservation r) {
        billing.add(r.customer(), r.id(), r.price());
    }

    // 取消：取消料だけを請求する
    @Override
    public void onCancel(Reservation r, int cancelFee) {
        // この予約の明細を、台帳から取り除く
        billing.remove(r.id());
        // 取消料があるときだけ、明細に加える
        if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
    }

    // 延長：追加料金を、明細に加える
    @Override
    public void onExtend(Reservation r, int extraPrice) {
        billing.add(r.customer(), r.id(), extraPrice);
    }
}
