package rental;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/** 問い合わせ。お客さんの最初のメールで作り、未対応から始まる。 */
public class Inquiry {
    private final Customer customer;
    private final List<Message> messages = new ArrayList<>();
    private InquiryStatus status;
    // 担当のスタッフ。未対応の間は、いない
    private Staff assignee;
    // 今の状態になった日時
    private LocalDateTime statusSince;
    // この状態で知らせたか
    private boolean notified;

    public Inquiry(Mail mail) {
        this.customer = mail.from();
        append(mail.body(), mail.receivedAt());
        changeStatus(InquiryStatus.NOT_STARTED, mail.receivedAt());
    }

    // 状態を変える。日時を覚え直し、「知らせたか」を戻す
    public void changeStatus(InquiryStatus next, LocalDateTime at) {
        status = next;
        statusSince = at;
        notified = false;
    }

    // 今の状態になってから、days 日（ちょうどを含む）たったか
    public boolean hasPassed(int days, LocalDateTime now) {
        return !now.isBefore(statusSince.plusDays(days));
    }

    // やり取りを追記する
    public void append(String text, LocalDateTime at) {
        messages.add(new Message(text, at));
    }

    public void assignTo(Staff staff) { assignee = staff; }
    public void markNotified() { notified = true; }

    public Customer customer() { return customer; }
    public List<Message> messages() { return List.copyOf(messages); }
    public InquiryStatus status() { return status; }
    public Staff assignee() { return assignee; }
    public LocalDateTime statusSince() { return statusSince; }
    public boolean notified() { return notified; }
}
