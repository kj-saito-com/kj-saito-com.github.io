package rental.switchform;

import rental.BillingLedger;
import rental.CardGateway;

/** 部品を組み立てる場所。 */
public class AppSetup {
    public static ReservationService create(BillingLedger billing, CardGateway cards) {
        return new ReservationService(new PaymentService(billing, cards));
    }
}
