package rental.state;

import java.time.LocalDateTime;

import rental.Inquiry;
import rental.InquiryStatus;
import rental.Mail;
import rental.Notifier;
import rental.Outbox;
import rental.Staff;

/** 対応中のときの動作。 */
public class InProgress implements InquiryState {
    // 社内に知らせる部品
    private final Notifier notifier;
    // お客さんにメールを送る部品
    private final Outbox outbox;

    public InProgress(Notifier notifier, Outbox outbox) {
        this.notifier = notifier;
        this.outbox = outbox;
    }

    // メールが届く：追記して、担当に知らせる
    @Override
    public void customerMail(Inquiry q, Mail mail) {
        q.append(mail.body(), mail.receivedAt());
        notifier.toAssignee(q, "お客さんから追加の連絡");
    }

    // 返信する：送って、返信待ちへ
    @Override
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        outbox.send(q, text);
        q.append(text, now);
        q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
    }

    // 時間がたつ：2日で、担当に一度だけ催促する
    @Override
    public void timePassed(Inquiry q, LocalDateTime now) {
        if (!q.notified() && q.hasPassed(2, now)) {
            notifier.toAssignee(q, "対応中になってから2日たった");
            q.markNotified();
        }
    }
}
