package rental.switchform;

import rental.BillingLedger;
import rental.CardGateway;
import rental.PrepaidLedger;

/** 部品を組み立てる場所。 */
public class AppSetup {
    // 部品を組み立てる
    public static ReservationService create(BillingLedger billing, CardGateway cards, PrepaidLedger prepaid) {
        return new ReservationService(new PaymentService(billing, cards, prepaid));
    }
}
