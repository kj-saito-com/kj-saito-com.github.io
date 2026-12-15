package rental.switchform;

import rental.BillingLedger;
import rental.CardGateway;
import rental.Reservation;

/** 支払いの処理。操作ごとのメソッドの中で、支払い方法を switch で分ける。 */
public class PaymentService {
    private final BillingLedger billing;   // 月次請求の明細
    private final CardGateway cards;       // カード会社の API

    public PaymentService(BillingLedger billing, CardGateway cards) {
        this.billing = billing;
        this.cards = cards;
    }

    public void onConfirm(Reservation r) {
        switch (r.paymentMethod()) {
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), r.price());
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), r.price());
        }
    }

    public void onCancel(Reservation r, int cancelFee) {
        switch (r.paymentMethod()) {
            case MONTHLY_BILLING -> {
                billing.remove(r.id());
                if (cancelFee > 0) billing.add(r.customer(), r.id(), cancelFee);
            }
            case CARD -> cards.refund(r.id(), r.price() - cancelFee);
        }
    }

    public void onExtend(Reservation r, int extraPrice) {
        switch (r.paymentMethod()) {
            case MONTHLY_BILLING -> billing.add(r.customer(), r.id(), extraPrice);
            case CARD -> cards.charge(r.id(), r.customer().cardToken(), extraPrice);
        }
    }
}
