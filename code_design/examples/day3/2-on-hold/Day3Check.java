import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import rental.Customer;
import rental.Inquiry;
import rental.InquiryRepository;
import rental.InquiryStatus;
import rental.Mail;
import rental.Message;
import rental.RecordingNotifier;
import rental.RecordingOutbox;
import rental.Staff;

/**
 * switch の形と、状態ごとにクラスにまとめる形に、同じ入力を渡して結果を確かめる。日時は固定する。
 * 1. 仕様から決めた期待値と合うこと（同じ誤りが両方の形にあると、2 だけでは見つからないため）
 * 2. 両方の形で、通知・送信の記録と、問い合わせの状態が一致すること
 *
 * 引数に forgotten-case を付けると、switch の形の customerMail から、保留の case だけを消したときの動きを確かめる
 * （消したコードは、CI の check_examples.py が作る）。
 */
public class Day3Check {
    // 問い合わせが届いた日時
    private static final LocalDateTime START = LocalDateTime.of(2026, 4, 1, 10, 0);
    private static final Customer CUSTOMER = new Customer("青葉商事", "card-001");
    private static final Staff SATO = new Staff("佐藤");
    private static int failures = 0;

    /** 2つの形の InquiryService を、同じ呼び方で使うための入口。 */
    interface Desk {
        void customerMail(Inquiry q, Mail mail);
        void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now);
        void timePassed(Inquiry q, LocalDateTime now);
        void hold(Inquiry q, LocalDateTime now);
        void release(Inquiry q, LocalDateTime now);
    }

    record SwitchDesk(rental.switchform.InquiryService service) implements Desk {
        public void customerMail(Inquiry q, Mail mail) { service.customerMail(q, mail); }
        public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) { service.staffReply(q, staff, text, now); }
        public void timePassed(Inquiry q, LocalDateTime now) { service.timePassed(q, now); }
        public void hold(Inquiry q, LocalDateTime now) { service.hold(q, now); }
        public void release(Inquiry q, LocalDateTime now) { service.release(q, now); }
    }

    record StateDesk(rental.state.InquiryService service) implements Desk {
        public void customerMail(Inquiry q, Mail mail) { service.customerMail(q, mail); }
        public void staffReply(Inquiry q, Staff staff, String text, LocalDateTime now) { service.staffReply(q, staff, text, now); }
        public void timePassed(Inquiry q, LocalDateTime now) { service.timePassed(q, now); }
        public void hold(Inquiry q, LocalDateTime now) { service.hold(q, now); }
        public void release(Inquiry q, LocalDateTime now) { service.release(q, now); }
    }

    /** 問い合わせ1件と、その対応に使う部品の一式。形ごとに新しく作る。 */
    static class Scene {
        final RecordingNotifier notifier = new RecordingNotifier();
        final RecordingOutbox outbox = new RecordingOutbox();
        final InquiryRepository inquiries = new InquiryRepository();
        final Inquiry q = new Inquiry(new Mail(CUSTOMER, "駐車場はありますか", START));
        final Desk desk;

        Scene(String form) {
            inquiries.save(q);
            desk = switch (form) {
                case "switch" -> new SwitchDesk(rental.switchform.AppSetup.create(notifier, outbox, inquiries));
                case "クラス" -> new StateDesk(rental.state.AppSetup.create(notifier, outbox, inquiries));
                // 保留の登録だけを忘れた形
                case "登録忘れ" -> new StateDesk(new rental.state.InquiryService(Map.of(
                        InquiryStatus.NOT_STARTED, new rental.state.NotStarted(notifier, outbox),
                        InquiryStatus.IN_PROGRESS, new rental.state.InProgress(notifier, outbox),
                        InquiryStatus.WAITING_CUSTOMER, new rental.state.WaitingCustomer(notifier, outbox),
                        InquiryStatus.CLOSED, new rental.state.Closed(notifier, inquiries))));
                default -> throw new IllegalArgumentException(form);
            };
        }

        void mail(String body, LocalDateTime at) { desk.customerMail(q, new Mail(CUSTOMER, body, at)); }
        void reply(String text, LocalDateTime at) { desk.staffReply(q, SATO, text, at); }
        void patrol(LocalDateTime at) { desk.timePassed(q, at); }

        // 返信待ちにする（スタッフが返信する）
        LocalDateTime toWaiting() {
            LocalDateTime at = START.plusHours(1);
            reply("あります", at);
            return at;
        }

        // 対応中にする（返信待ちのときに、お客さんのメールが届く）
        LocalDateTime toInProgress() {
            LocalDateTime at = toWaiting().plusHours(1);
            mail("何台とめられますか", at);
            return at;
        }

        // 保留にする。対応中になった1日後
        LocalDateTime toOnHold() {
            LocalDateTime at = toInProgress().plusDays(1);
            desk.hold(q, at);
            return at;
        }

        // 完了にする（返信待ちのまま、7日たつ）
        LocalDateTime toClosed() {
            LocalDateTime at = toWaiting().plusDays(7);
            patrol(at);
            return at;
        }

        int notices() { return notifier.calls().size(); }
        String lastNotice() { return notices() == 0 ? "なし" : notifier.calls().get(notices() - 1); }
        String lastMessage() { return q.messages().get(q.messages().size() - 1).text(); }

        String record() {
            StringBuilder all = new StringBuilder("知らせ=" + notifier.calls() + " 送信=" + outbox.sent());
            for (Inquiry i : inquiries.all()) {
                all.append(" [").append(i.status()).append(" ").append(i.statusSince()).append(" 知らせた=").append(i.notified())
                        .append(" 担当=").append(i.assignee()).append(" ").append(i.messages()).append("]");
            }
            return all.toString();
        }
    }

    public static void main(String[] args) {
        if (args.length == 1 && args[0].equals("forgotten-case")) {
            System.out.println("【customerMail に、保留の case を足し忘れたとき（switch の形）】");
            forgottenCase();
        } else {
            for (String form : List.of("switch", "クラス")) {
                System.out.println("【" + form + " の形】");
                notStarted(form);
                waitingCustomer(form);
                inProgress(form);
                onHold(form);
                release(form);
                closed(form);
                holdOnlyWhenInProgress(form);
            }
            System.out.println("【保留の登録を忘れたとき（クラスの形）】");
            forgottenRegistration();
            System.out.println("【両方の形の一致】");
            for (InquiryStatus status : InquiryStatus.values()) {
                check(status + "：3つの入力の記録と、問い合わせの状態", history("switch", status), history("クラス", status));
            }
        }
        if (failures > 0) {
            System.out.println("NG が " + failures + " 件あります");
            System.exit(1);
        }
        System.out.println("すべて OK");
    }

    static void notStarted(String form) {
        Scene s = new Scene(form);
        s.mail("車で行きます", START.plusMinutes(5));
        check("未対応：メールは追記する", "車で行きます", s.lastMessage());
        check("　状態", InquiryStatus.NOT_STARTED, s.q.status());
        check("　知らせない", 0, s.notices());
        onceAt("未対応：1日", s, START.plusDays(1), "責任者：未対応のまま1日たった");

        Scene r = new Scene(form);
        r.reply("あります", START.plusHours(1));
        check("未対応に返信：担当が付く", SATO, r.q.assignee());
        check("　送った返信", List.of("青葉商事：あります"), r.outbox.sent());
        check("　追記", "あります", r.lastMessage());
        check("　状態", InquiryStatus.WAITING_CUSTOMER, r.q.status());
    }

    static void waitingCustomer(String form) {
        Scene s = new Scene(form);
        LocalDateTime since = s.toWaiting();
        s.reply("屋根はありません", since.plusDays(1));
        check("返信待ちの追伸：送った返信", List.of("青葉商事：あります", "青葉商事：屋根はありません"), s.outbox.sent());
        check("　追記", "屋根はありません", s.lastMessage());
        check("　状態", InquiryStatus.WAITING_CUSTOMER, s.q.status());
        // 追伸を送っても、返信待ちになった日時から数える
        s.patrol(since.plusDays(7).minusMinutes(1));
        check("返信待ち：7日の1分前は、そのまま", InquiryStatus.WAITING_CUSTOMER, s.q.status());
        s.patrol(since.plusDays(7));
        check("返信待ち：7日ちょうどで、完了", InquiryStatus.CLOSED, s.q.status());
        check("　知らせない", 0, s.notices());
    }

    static void inProgress(String form) {
        Scene s = new Scene(form);
        LocalDateTime since = s.toInProgress();
        check("返信待ちにメール：追記", "何台とめられますか", s.lastMessage());
        check("　状態", InquiryStatus.IN_PROGRESS, s.q.status());
        check("　知らせ", List.of("担当 佐藤：お客さんから返信"), s.notifier.calls());
        s.mail("2台です", since.plusDays(1));
        check("対応中にメール：追記", "2台です", s.lastMessage());
        check("　知らせ", "担当 佐藤：お客さんから追加の連絡", s.lastNotice());
        check("　状態", InquiryStatus.IN_PROGRESS, s.q.status());
        // メールが届いても、対応中になった日時から数える
        onceAt("対応中：2日", s, since.plusDays(2), "担当 佐藤：対応中になってから2日たった");
        s.reply("3台までです", since.plusDays(3));
        check("対応中に返信：送った返信", List.of("青葉商事：あります", "青葉商事：3台までです"), s.outbox.sent());
        check("　追記", "3台までです", s.lastMessage());
        check("　状態", InquiryStatus.WAITING_CUSTOMER, s.q.status());
    }

    static void onHold(String form) {
        Scene s = new Scene(form);
        LocalDateTime since = s.toOnHold();
        check("保留にする：状態", InquiryStatus.ON_HOLD, s.q.status());
        s.mail("急いでいます", since.plusDays(1));
        check("保留中にメール：追記", "急いでいます", s.lastMessage());
        check("　知らせ", "担当 佐藤：保留中にお客さんから連絡", s.lastNotice());
        check("　状態", InquiryStatus.ON_HOLD, s.q.status());
        onceAt("保留：3日", s, since.plusDays(3), "担当 佐藤：保留にしてから3日たった");
        // 保留にし直すと、その日時から数えて、また一度知らせる
        s.desk.release(s.q, since.plusDays(4));
        s.desk.hold(s.q, since.plusDays(5));
        onceAt("保留にし直す：3日", s, since.plusDays(8), "担当 佐藤：保留にしてから3日たった");
        s.reply("確認できました", since.plusDays(9));
        check("保留中に返信：送った返信", List.of("青葉商事：あります", "青葉商事：確認できました"), s.outbox.sent());
        check("　追記", "確認できました", s.lastMessage());
        check("　状態", InquiryStatus.WAITING_CUSTOMER, s.q.status());
    }

    static void release(String form) {
        Scene s = new Scene(form);
        LocalDateTime held = s.toOnHold();
        // 保留にする前の、対応中になった日時から数えると、とうに2日を過ぎている
        LocalDateTime released = held.plusDays(2);
        s.desk.release(s.q, released);
        check("保留を解く：状態", InquiryStatus.IN_PROGRESS, s.q.status());
        int before = s.notices();
        s.patrol(released);
        check("　解いた直後は、催促しない", before, s.notices());
        onceAt("保留を解いてから：2日", s, released.plusDays(2), "担当 佐藤：対応中になってから2日たった");
    }

    static void closed(String form) {
        Scene s = new Scene(form);
        LocalDateTime since = s.toClosed();
        checkThrows("完了に返信：できない", IllegalStateException.class, () -> s.reply("その後いかがですか", since.plusDays(1)));
        check("　返信は送られない", List.of("青葉商事：あります"), s.outbox.sent());
        s.patrol(since.plusDays(30));
        check("完了：時間がたっても、知らせない", 0, s.notices());
        check("　状態", InquiryStatus.CLOSED, s.q.status());

        s.mail("追加の質問です", since.plusDays(7).minusMinutes(1));
        check("完了から7日の1分前のメール：再開", InquiryStatus.IN_PROGRESS, s.q.status());
        check("　追記", "追加の質問です", s.lastMessage());
        check("　知らせ", List.of("担当 佐藤：完了した問い合わせに、お客さんから連絡"), s.notifier.calls());
        check("　問い合わせは1件のまま", 1, s.inquiries.all().size());

        Scene n = new Scene(form);
        LocalDateTime at = n.toClosed().plusDays(7);
        n.mail("別の質問です", at);
        check("完了から7日ちょうどのメール：新しい問い合わせ", 2, n.inquiries.all().size());
        Inquiry opened = n.inquiries.all().get(1);
        check("　新しいほうの状態", InquiryStatus.NOT_STARTED, opened.status());
        check("　新しいほうの中身", List.of(new Message("別の質問です", at)), opened.messages());
        check("　元の問い合わせは、完了のまま", InquiryStatus.CLOSED, n.q.status());
        check("　元の問い合わせには、追記しない", "あります", n.lastMessage());
    }

    static void holdOnlyWhenInProgress(String form) {
        for (InquiryStatus status : InquiryStatus.values()) {
            if (status != InquiryStatus.IN_PROGRESS) {
                Scene s = at(form, status);
                checkThrows(status + " を保留にする：できない", IllegalStateException.class, () -> s.desk.hold(s.q, START.plusDays(20)));
                check("　状態", status, s.q.status());
            }
            if (status != InquiryStatus.ON_HOLD) {
                Scene s = at(form, status);
                checkThrows(status + " の保留を解く：できない", IllegalStateException.class, () -> s.desk.release(s.q, START.plusDays(20)));
                check("　状態", status, s.q.status());
            }
        }
    }

    static void forgottenRegistration() {
        Scene s = new Scene("登録忘れ");
        LocalDateTime since = s.toOnHold();
        check("保留にはできる", InquiryStatus.ON_HOLD, s.q.status());
        checkThrows("最初の入力が、お客さんのメール：例外", NullPointerException.class, () -> s.mail("急いでいます", since.plusDays(1)));
        checkThrows("最初の入力が、スタッフの返信：例外", NullPointerException.class, () -> s.reply("確認できました", since.plusDays(1)));
        checkThrows("最初の入力が、時間の経過：例外", NullPointerException.class, () -> s.patrol(since.plusDays(1)));
    }

    static void forgottenCase() {
        Scene s = new Scene("switch");
        LocalDateTime since = s.toOnHold();
        List<Message> messages = s.q.messages();
        List<String> calls = s.notifier.calls();
        s.mail("急いでいます", since.plusDays(1));
        check("保留中のメールが、追記されない", messages, s.q.messages());
        check("担当にも知らせない", calls, s.notifier.calls());
        check("状態は保留のまま", InquiryStatus.ON_HOLD, s.q.status());
        check("新しい問い合わせにもならない", 1, s.inquiries.all().size());
    }

    /** 問い合わせを、決めた状態にする。 */
    static Scene at(String form, InquiryStatus status) {
        Scene s = new Scene(form);
        switch (status) {
            case NOT_STARTED -> { }
            case IN_PROGRESS -> s.toInProgress();
            case WAITING_CUSTOMER -> s.toWaiting();
            case ON_HOLD -> s.toOnHold();
            case CLOSED -> s.toClosed();
        }
        if (s.q.status() != status) throw new IllegalStateException(status + " から始められない：" + s.q.status());
        return s;
    }

    /** 決めた状態から3つの入力を、それぞれ別に渡したときの記録。 */
    static List<String> history(String form, InquiryStatus status) {
        Scene mail = at(form, status);
        mail.mail("質問です", mail.q.statusSince().plusDays(1));
        Scene late = at(form, status);
        late.mail("質問です", late.q.statusSince().plusDays(10));
        Scene reply = at(form, status);
        String thrown = "例外なし";
        try {
            reply.reply("回答です", reply.q.statusSince().plusDays(1));
        } catch (IllegalStateException e) {
            thrown = e.getMessage();
        }
        Scene time = at(form, status);
        LocalDateTime since = time.q.statusSince();
        for (int hours = 0; hours <= 24 * 10; hours++) time.patrol(since.plusHours(hours));
        return List.of(mail.record(), late.record(), reply.record() + thrown, time.record());
    }

    /** limit の1分前は知らせず、ちょうどで一度だけ知らせ、もう一度見回っても増えない。 */
    static void onceAt(String what, Scene s, LocalDateTime limit, String expected) {
        int before = s.notices();
        s.patrol(limit.minusMinutes(1));
        check(what + "の1分前は、知らせない", before, s.notices());
        s.patrol(limit);
        check(what + "ちょうどで、知らせる", expected, s.lastNotice());
        check("　増えたのは1件", before + 1, s.notices());
        s.patrol(limit.plusMinutes(1));
        check("　もう一度見回っても、増えない", before + 1, s.notices());
    }

    static void checkThrows(String what, Class<? extends RuntimeException> expected, Runnable operation) {
        Object actual = "例外は起きなかった";
        try {
            operation.run();
        } catch (RuntimeException e) {
            actual = e.getClass();
        }
        check(what, expected, actual);
    }

    static void check(String what, Object expected, Object actual) {
        if (Objects.equals(expected, actual)) {
            System.out.println("OK " + what);
        } else {
            System.out.println("NG " + what + "：期待 " + expected + " / 実際 " + actual);
            failures++;
        }
    }
}
