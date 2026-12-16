package rental.state;

import java.time.LocalDateTime;

import rental.Inquiry;
import rental.InquiryStatus;
import rental.Mail;
import rental.Notifier;
import rental.Outbox;
import rental.Staff;

/** 未対応のときの動作。 */
public class NotStarted implements InquiryState {
    // 社内に知らせる部品
    private final Notifier notifier;
    // お客さんにメールを送る部品
    private final Outbox outbox;

    public NotStarted(Notifier notifier, Outbox outbox) {
        this.notifier = notifier;
        this.outbox = outbox;
    }

    // メールが届く：追記するだけ
    @Override
    public void customerMail(Inquiry q, Mail mail) {
        q.append(mail.body(), mail.receivedAt());
    }

    // 返信する：担当を自分にして送り、返信待ちへ
    @Override
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        q.assignTo(staff);
        outbox.send(q, text);
        q.append(text, now);
        q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
    }

    // 時間がたつ：1日で、責任者に一度だけ知らせる
    @Override
    public void timePassed(Inquiry q, LocalDateTime now) {
        if (!q.notified() && q.hasPassed(1, now)) {
            notifier.toManager(q, "未対応のまま1日たった");
            q.markNotified();
        }
    }
}
