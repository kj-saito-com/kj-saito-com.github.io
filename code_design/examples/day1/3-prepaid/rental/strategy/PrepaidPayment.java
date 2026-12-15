package rental.strategy;

import rental.PrepaidLedger;
import rental.Reservation;

/** 前払いの処理。 */
public class PrepaidPayment implements Payment {
    // 前払いの残高の台帳
    private final PrepaidLedger prepaid;

    public PrepaidPayment(PrepaidLedger prepaid) {
        this.prepaid = prepaid;
    }

    // 確定：残高から、予約の料金を引く
    @Override
    public void onConfirm(Reservation r) {
        prepaid.withdraw(r.customer(), r.price());
    }

    // 取消：予約の料金から取消料を
    // 引いた額を、残高に戻す
    @Override
    public void onCancel(Reservation r, int cancelFee) {
        prepaid.deposit(r.customer(), r.price() - cancelFee);
    }

    // 延長：残高から、追加料金を引く
    @Override
    public void onExtend(Reservation r, int extraPrice) {
        prepaid.withdraw(r.customer(), extraPrice);
    }
}
