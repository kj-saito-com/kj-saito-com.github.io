package rental.state;

import java.time.LocalDateTime;

import rental.Inquiry;
import rental.InquiryRepository;
import rental.InquiryStatus;
import rental.Mail;
import rental.Notifier;
import rental.Staff;

/** 完了のときの動作。 */
public class Closed implements InquiryState {
    // 社内に知らせる部品
    private final Notifier notifier;
    // 問い合わせの保存先
    private final InquiryRepository inquiries;

    public Closed(Notifier notifier, InquiryRepository inquiries) {
        this.notifier = notifier;
        this.inquiries = inquiries;
    }

    // メールが届く：7日たつ前なら再開し、7日からは新しい問い合わせを起こす
    @Override
    public void customerMail(Inquiry q, Mail mail) {
        if (q.hasPassed(7, mail.receivedAt())) {
            inquiries.save(new Inquiry(mail));
        } else {
            q.append(mail.body(), mail.receivedAt());
            q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
            notifier.toAssignee(q, "完了した問い合わせに、お客さんから連絡");
        }
    }

    // 返信する：できないので、例外を投げて止まる
    @Override
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        throw new IllegalStateException("完了した問い合わせには返信できません");
    }

    // 時間がたつ：何もしない
    @Override
    public void timePassed(Inquiry q, LocalDateTime now) {
    }
}
