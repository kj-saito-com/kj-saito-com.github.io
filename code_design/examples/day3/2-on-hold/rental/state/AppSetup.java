package rental.state;

import java.util.Map;

import rental.InquiryRepository;
import rental.InquiryStatus;
import rental.Notifier;
import rental.Outbox;

/** 部品を組み立てる場所。 */
public class AppSetup {
    // 部品を組み立てる
    public static InquiryService create(Notifier notifier, Outbox outbox, InquiryRepository inquiries) {
        // 状態と、その状態の動作をまとめた部品の対応
        return new InquiryService(Map.of(
                InquiryStatus.NOT_STARTED, new NotStarted(notifier, outbox),
                InquiryStatus.IN_PROGRESS, new InProgress(notifier, outbox),
                InquiryStatus.WAITING_CUSTOMER, new WaitingCustomer(notifier, outbox),
                // 足す（登録の1行）
                InquiryStatus.ON_HOLD, new OnHold(notifier, outbox),
                InquiryStatus.CLOSED, new Closed(notifier, inquiries)));
    }
}
