package rental.state;

import java.time.LocalDateTime;

import rental.Inquiry;
import rental.Mail;
import rental.Staff;

/** 問い合わせの状態ごとの動作。どの状態も、3つの入力に答える。 */
public interface InquiryState {
    // お客さんのメールが届いたとき
    void customerMail(Inquiry q, Mail mail);

    // スタッフが返信するとき
    void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now);

    // 時間がたったとき（定期的な見回りが、今の日時を渡して呼ぶ）
    void timePassed(Inquiry q, LocalDateTime now);
}
