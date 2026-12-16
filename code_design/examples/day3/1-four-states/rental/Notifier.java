package rental;

/** 社内に知らせる部品。 */
public interface Notifier {
    // 問い合わせの担当に知らせる
    void toAssignee(Inquiry q, String text);

    // 責任者に知らせる
    void toManager(Inquiry q, String text);
}
