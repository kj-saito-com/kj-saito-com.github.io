package rental.strategy;

import rental.CardGateway;
import rental.Reservation;

/** カード払いの処理。 */
public class CardPayment implements Payment {
    private final CardGateway cards;

    public CardPayment(CardGateway cards) {
        this.cards = cards;
    }

    @Override
    public void onConfirm(Reservation r) {
        cards.charge(r.id(), r.customer().cardToken(), r.price());
    }

    @Override
    public void onCancel(Reservation r, int cancelFee) {
        cards.refund(r.id(), r.price() - cancelFee);
    }

    @Override
    public void onExtend(Reservation r, int extraPrice) {
        cards.charge(r.id(), r.customer().cardToken(), extraPrice);
    }
}
