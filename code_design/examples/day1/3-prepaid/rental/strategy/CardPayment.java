package rental.strategy;

import rental.CardGateway;
import rental.Reservation;

/** カード払いの処理。 */
public class CardPayment implements Payment {
    // カード会社の API を呼び出す部品
    private final CardGateway cards;

    public CardPayment(CardGateway cards) {
        this.cards = cards;
    }

    // 確定：予約の料金を、カードに請求する
    // （cardToken は、登録したカードを表す文字列）
    @Override
    public void onConfirm(Reservation r) {
        cards.charge(r.id(), r.customer().cardToken(), r.price());
    }

    // 取消：予約の料金から取消料を
    // 引いた額を、返金する
    @Override
    public void onCancel(Reservation r, int cancelFee) {
        cards.refund(r.id(), r.price() - cancelFee);
    }

    // 延長：追加料金を、カードに請求する
    @Override
    public void onExtend(Reservation r, int extraPrice) {
        cards.charge(r.id(), r.customer().cardToken(), extraPrice);
    }
}
