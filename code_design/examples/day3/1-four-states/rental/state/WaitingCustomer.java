package rental.state;

import java.time.LocalDateTime;

import rental.Inquiry;
import rental.InquiryStatus;
import rental.Mail;
import rental.Notifier;
import rental.Outbox;
import rental.Staff;

/** お客さんの返信待ちのときの動作。 */
public class WaitingCustomer implements InquiryState {
    // 社内に知らせる部品
    private final Notifier notifier;
    // お客さんにメールを送る部品
    private final Outbox outbox;

    public WaitingCustomer(Notifier notifier, Outbox outbox) {
        this.notifier = notifier;
        this.outbox = outbox;
    }

    // メールが届く：追記して対応中に戻し、担当に知らせる
    @Override
    public void customerMail(Inquiry q, Mail mail) {
        q.append(mail.body(), mail.receivedAt());
        q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
        notifier.toAssignee(q, "お客さんから返信");
    }

    // 返信する：追伸として送る。返信待ちのまま
    @Override
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        outbox.send(q, text);
        q.append(text, now);
    }

    // 時間がたつ：7日で、完了にする
    @Override
    public void timePassed(Inquiry q, LocalDateTime now) {
        if (q.hasPassed(7, now)) {
            q.changeStatus(InquiryStatus.CLOSED, now);
        }
    }
}
