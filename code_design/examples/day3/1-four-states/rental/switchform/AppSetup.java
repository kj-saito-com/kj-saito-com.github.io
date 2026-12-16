package rental.switchform;

import rental.InquiryRepository;
import rental.Notifier;
import rental.Outbox;

/** 部品を組み立てる場所。 */
public class AppSetup {
    // 部品を組み立てる
    public static InquiryService create(Notifier notifier, Outbox outbox, InquiryRepository inquiries) {
        return new InquiryService(notifier, outbox, inquiries);
    }
}
