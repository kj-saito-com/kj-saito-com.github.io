package rental.switchform;

import rental.BillingLedger;
import rental.CardGateway;
import rental.Reservation;

/** 支払いの処理。操作ごとのメソッドの中で、支払い方法を switch で分ける。 */
public class PaymentService {
    // 月次請求の明細をためておく台帳
    private final BillingLedger billing;
    // カード会社の API を呼び出す部品
    private final CardGateway cards;

    public PaymentService(BillingLedger billing, CardGateway cards) {
        this.billing = billing;
        this.cards = cards;
    }

    // お客さんが、仮予約を確定したとき
    public void onConfirm(Reservation r) {
        switch (r.paymentMethod()) {
            // 確定：予約の料金を、
            // 明細に加える
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), r.price());
            // 確定：予約の料金を、
            // カードに請求する
            // （cardToken は、登録した
            // カードを表す文字列）
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), r.price());
        }
    }

    // 確定した予約を、利用の前に取り消したとき
    public void onCancel(Reservation r, int cancelFee) {
        switch (r.paymentMethod()) {
            // 取消：取消料だけを
            // 請求する
            case MONTHLY_BILLING -> {
                // この予約の明細を、
                // 台帳から取り除く
                billing.remove(r.id());
                // 取消料があるときだけ、
                // 明細に加える
                if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
            }
            // 取消：予約の料金から取消料を
            // 引いた額を、返金する
            case CARD -> cards.refund(r.id(), r.price() - cancelFee);
        }
    }

    // 利用の当日に、時間を延ばしたとき
    public void onExtend(Reservation r, int extraPrice) {
        switch (r.paymentMethod()) {
            // 延長：追加料金を、
            // 明細に加える
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), extraPrice);
            // 延長：追加料金を、
            // カードに請求する
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), extraPrice);
        }
    }
}
