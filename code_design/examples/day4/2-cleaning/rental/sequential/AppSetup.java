package rental.sequential;

import java.util.Map;

import rental.CleaningService;
import rental.FailureLog;
import rental.FrontDesk;
import rental.Mailer;
import rental.Payment;
import rental.PaymentMethod;
import rental.ReservationRepository;
import rental.RoomSlots;

/** 部品を組み立てる場所。 */
public class AppSetup {
    // 部品を組み立てる
    public static ReservationService create(
            Map<PaymentMethod, Payment> payments,
            RoomSlots slots,
            ReservationRepository reservations,
            Mailer mailer,
            CleaningService cleaning,
            FrontDesk frontDesk,
            FailureLog failures) {
        return new ReservationService(
                payments,
                slots,
                reservations,
                mailer,
                cleaning,
                frontDesk,
                failures);
    }
}
