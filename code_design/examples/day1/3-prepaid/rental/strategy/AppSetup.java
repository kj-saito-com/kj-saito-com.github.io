package rental.strategy;

import rental.BillingLedger;
import rental.CardGateway;
import rental.PrepaidLedger;

/** 部品を組み立てる場所。 */
public class AppSetup {
    public static ReservationService create(BillingLedger billing, CardGateway cards, PrepaidLedger prepaid) {
        Payments payments = new Payments(
                new MonthlyBilling(billing), new CardPayment(cards), new PrepaidPayment(prepaid));
        return new ReservationService(payments);
    }
}
