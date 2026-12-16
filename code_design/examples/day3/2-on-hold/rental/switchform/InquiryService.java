package rental.switchform;

import java.time.LocalDateTime;

import rental.Inquiry;
import rental.InquiryRepository;
import rental.InquiryStatus;
import rental.Mail;
import rental.Notifier;
import rental.Outbox;
import rental.Staff;

/** 問い合わせ対応。入力ごとのメソッドの中で、状態を switch で分ける。 */
public class InquiryService {
    // 社内に知らせる部品
    private final Notifier notifier;
    // お客さんにメールを送る部品
    private final Outbox outbox;
    // 問い合わせの保存先
    private final InquiryRepository inquiries;

    public InquiryService(Notifier notifier, Outbox outbox, InquiryRepository inquiries) {
        this.notifier = notifier;
        this.outbox = outbox;
        this.inquiries = inquiries;
    }

    // お客さんのメールが届いたとき
    public void customerMail(Inquiry q, Mail mail) {
        switch (q.status()) {
            // メールが届く：追記するだけ
            case NOT_STARTED -> q.append(mail.body(), mail.receivedAt());
            // メールが届く：追記して、担当に知らせる
            case IN_PROGRESS -> {
                q.append(mail.body(), mail.receivedAt());
                notifier.toAssignee(q, "お客さんから追加の連絡");
            }
            // メールが届く：追記して対応中に戻し、担当に知らせる
            case WAITING_CUSTOMER -> {
                q.append(mail.body(), mail.receivedAt());
                q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
                notifier.toAssignee(q, "お客さんから返信");
            }
            // 足す
            // メールが届く：追記して、担当に知らせる。保留のまま
            case ON_HOLD -> {
                q.append(mail.body(), mail.receivedAt());
                notifier.toAssignee(q, "保留中にお客さんから連絡");
            }
            // メールが届く：7日たつ前なら再開し、7日からは新しい問い合わせを起こす
            case CLOSED -> {
                if (q.hasPassed(7, mail.receivedAt())) {
                    inquiries.save(new Inquiry(mail));
                } else {
                    q.append(mail.body(), mail.receivedAt());
                    q.changeStatus(InquiryStatus.IN_PROGRESS, mail.receivedAt());
                    notifier.toAssignee(q, "完了した問い合わせに、お客さんから連絡");
                }
            }
        }
    }

    // スタッフが返信するとき
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        switch (q.status()) {
            // 返信する：担当を自分にして送り、返信待ちへ
            case NOT_STARTED -> {
                q.assignTo(staff);
                outbox.send(q, text);
                q.append(text, now);
                q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
            }
            // 返信する：送って、返信待ちへ
            case IN_PROGRESS -> {
                outbox.send(q, text);
                q.append(text, now);
                q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
            }
            // 返信する：追伸として送る。返信待ちのまま
            case WAITING_CUSTOMER -> {
                outbox.send(q, text);
                q.append(text, now);
            }
            // 足す
            // 返信する：送って、返信待ちへ
            case ON_HOLD -> {
                outbox.send(q, text);
                q.append(text, now);
                q.changeStatus(InquiryStatus.WAITING_CUSTOMER, now);
            }
            // 返信する：できないので、例外を投げて止まる
            case CLOSED -> throw new IllegalStateException("完了した問い合わせには返信できません");
        }
    }

    // 時間がたったとき（定期的な見回りが、今の日時を渡して呼ぶ）
    public void timePassed(Inquiry q, LocalDateTime now) {
        switch (q.status()) {
            // 時間がたつ：1日で、責任者に一度だけ知らせる
            case NOT_STARTED -> {
                if (!q.notified() && q.hasPassed(1, now)) {
                    notifier.toManager(q, "未対応のまま1日たった");
                    q.markNotified();
                }
            }
            // 時間がたつ：2日で、担当に一度だけ催促する
            case IN_PROGRESS -> {
                if (!q.notified() && q.hasPassed(2, now)) {
                    notifier.toAssignee(q, "対応中になってから2日たった");
                    q.markNotified();
                }
            }
            // 時間がたつ：7日で、完了にする
            case WAITING_CUSTOMER -> {
                if (q.hasPassed(7, now)) {
                    q.changeStatus(InquiryStatus.CLOSED, now);
                }
            }
            // 足す
            // 時間がたつ：3日で、担当に一度だけ知らせる
            case ON_HOLD -> {
                if (!q.notified() && q.hasPassed(3, now)) {
                    notifier.toAssignee(q, "保留にしてから3日たった");
                    q.markNotified();
                }
            }
            // 時間がたつ：何もしない
            case CLOSED -> { }
        }
    }

    // 足す
    // 対応中の問い合わせを、保留にする
    public void hold(Inquiry q, LocalDateTime now) {
        // 対応中でなければ、例外を投げて止まる
        requireStatus(q, InquiryStatus.IN_PROGRESS);
        q.changeStatus(InquiryStatus.ON_HOLD, now);
    }

    // 足す
    // 保留を解いて、対応中に戻す
    public void release(Inquiry q, LocalDateTime now) {
        // 保留でなければ、例外を投げて止まる
        requireStatus(q, InquiryStatus.ON_HOLD);
        q.changeStatus(InquiryStatus.IN_PROGRESS, now);
    }

    // 足す
    private static void requireStatus(Inquiry q, InquiryStatus expected) {
        if (q.status() != expected) {
            throw new IllegalStateException("この操作ができる状態ではありません：" + q.status());
        }
    }
}
