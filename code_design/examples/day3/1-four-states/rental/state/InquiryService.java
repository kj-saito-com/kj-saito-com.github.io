package rental.state;

import java.time.LocalDateTime;
import java.util.Map;

import rental.Inquiry;
import rental.InquiryStatus;
import rental.Mail;
import rental.Staff;

/** 問い合わせ対応。今の状態の部品を選んで、処理を任せる。 */
public class InquiryService {
    // 状態と、その状態の動作をまとめた部品の対応
    private final Map<InquiryStatus, InquiryState> states;

    public InquiryService(Map<InquiryStatus, InquiryState> states) {
        this.states = states;
    }

    // お客さんのメールが届いたとき
    public void customerMail(Inquiry q, Mail mail) {
        states.get(q.status()).customerMail(q, mail);
    }

    // スタッフが返信するとき
    public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) {
        states.get(q.status()).staffReply(q, staff, text, now);
    }

    // 時間がたったとき（定期的な見回りが、今の日時を渡して呼ぶ）
    public void timePassed(Inquiry q, LocalDateTime now) {
        states.get(q.status()).timePassed(q, now);
    }
}
