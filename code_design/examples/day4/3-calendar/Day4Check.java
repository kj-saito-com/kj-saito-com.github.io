import java.time.LocalTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

import rental.CleaningService;
import rental.Customer;
import rental.FailureLog;
import rental.FrontDesk;
import rental.Mailer;
import rental.Payment;
import rental.PaymentMethod;
import rental.Reservation;
import rental.ReservationRepository;
import rental.ReservationStatus;
import rental.RoomSlots;
import rental.SharedCalendar;

/**
 * 順に呼ぶ形と、知らせる形に、同じ操作をして結果を確かめる。
 * 1. 仕様から決めた期待値と合うこと（起きたことと、その順番）
 * 2. 両方の形の結果が一致すること
 * 引数を付けると、足し忘れたコードの動きを確かめる（CI で使う）。
 */
public class Day4Check {
    private static final List<String> CONFIRMED_EVENTS = List.of(
            "支払い（カード）：確定 R001 6000円",
            "保存 R001 CONFIRMED",
            "確定のメール R001",
            "清掃の手配 R001",
            "受付スタッフへ確定を通知 R001",
            "カレンダーに載せる R001");
    private static final List<String> CANCELLED_EVENTS = List.of(
            "支払い（カード）：取消 R001 取消料1000円",
            "枠を空ける R001",
            "保存 R001 CANCELLED",
            "取消のメール R001",
            "清掃の取消 R001",
            "受付スタッフへ取消を通知 R001",
            "カレンダーから消す R001");
    private static int failures = 0;

    interface Confirm { void run(Reservation r); }
    interface Cancel { void run(Reservation r, int cancelFee); }

    /** 起きたことを、順番に記録するだけの部品。broken に入れた名前の処理は、失敗する。 */
    static class Recorder implements RoomSlots, ReservationRepository, Mailer, CleaningService, FrontDesk, SharedCalendar {
        final List<String> events = new ArrayList<>();
        final Set<String> broken = new HashSet<>();
        final Set<String> onCalendar = new HashSet<>();
        // 保存先にある予約の状態。初めは仮予約で、保存できたときだけ変わる
        ReservationStatus stored = ReservationStatus.TENTATIVE;

        void happen(String what, String detail) {
            if (broken.contains(what)) throw new IllegalArgumentException(what + "に失敗");
            events.add(what + detail);
        }

        Payment payment(String method) {
            return new Payment() {
                @Override public void onConfirm(Reservation r) {
                    happen("支払い", "（" + method + "）：確定 " + r.id() + " " + r.price() + "円");
                }
                @Override public void onCancel(Reservation r, int cancelFee) {
                    happen("支払い", "（" + method + "）：取消 " + r.id() + " 取消料" + cancelFee + "円");
                }
                @Override public void onExtend(Reservation r, int extraPrice) {
                    throw new AssertionError("この確認では、延長しない");
                }
            };
        }

        @Override public void release(Reservation r) { happen("枠を空ける", " " + r.id()); }
        @Override public void save(Reservation r) {
            happen("保存", " " + r.id() + " " + r.status());
            stored = r.status();
        }
        @Override public void sendConfirmed(Reservation r) { happen("確定のメール", " " + r.id()); }
        @Override public void sendCancelled(Reservation r) { happen("取消のメール", " " + r.id()); }
        @Override public void arrange(Reservation r) { happen("清掃の手配", " " + r.id()); }
        @Override public void cancelFor(Reservation r) { happen("清掃の取消", " " + r.id()); }
        @Override public void notifyConfirmed(Reservation r) { happen("受付スタッフへ確定を通知", " " + r.id()); }
        @Override public void notifyCancelled(Reservation r) { happen("受付スタッフへ取消を通知", " " + r.id()); }
        @Override public void add(Reservation r) {
            happen("カレンダーに載せる", " " + r.id());
            onCalendar.add(r.id());
        }
        @Override public void remove(Reservation r) {
            happen("カレンダーから消す", " " + r.id());
            onCalendar.remove(r.id());
        }
    }

    /** 予約1件と、使う部品の一式。形ごとに新しく作る。 */
    static class Scene {
        final Recorder rec = new Recorder();
        final FailureLog failureLog = new FailureLog();
        final Reservation r;
        final Confirm confirm;
        final Cancel cancel;

        Scene(String form, PaymentMethod method) {
            r = new Reservation("R001", new Customer("青葉商事", "card-001"), method, 6_000, LocalTime.of(12, 0));
            Map<PaymentMethod, Payment> payments = Map.of(
                    PaymentMethod.MONTHLY_BILLING, rec.payment("月次請求"),
                    PaymentMethod.CARD, rec.payment("カード"));
            if (form.equals("順に呼ぶ")) {
                var service = rental.sequential.AppSetup.create(payments, rec, rec, rec, rec, rec, rec, failureLog);
                confirm = service::confirm;
                cancel = service::cancel;
            } else {
                var service = rental.listener.AppSetup.create(payments, rec, rec, rec, rec, rec, rec, failureLog);
                confirm = service::confirm;
                cancel = service::cancel;
            }
        }

        /** 失敗の記録。処理の名前の付け方は形ごとに違うので、予約と原因だけを取り出す。 */
        List<String> failed() {
            return failureLog.entries().stream().map(e -> e.reservationId() + " " + e.cause().getMessage()).toList();
        }

        String state() {
            return "保存先の状態=" + rec.stored + " 起きたこと=" + rec.events + " 失敗=" + failed() + " カレンダー=" + rec.onCalendar;
        }
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            switch (args[0]) {
                case "forgotten-cancel" -> forgottenCancel();
                case "forgotten-registration" -> forgottenRegistration();
                default -> throw new IllegalArgumentException(args[0]);
            }
        } else {
            for (String form : List.of("順に呼ぶ", "知らせる")) {
                System.out.println("【" + form + "形】");
                confirmThenCancel(form);
                afterwardsFails(form);
                saveFails(form);
                paymentFails(form);
                wrongStatus(form);
            }
            System.out.println("【両方の形の一致】");
            for (PaymentMethod method : List.of(PaymentMethod.MONTHLY_BILLING, PaymentMethod.CARD)) {
                for (String broken : List.of("なし", "支払い", "枠を空ける", "保存", "確定のメール", "取消のメール", "清掃の手配", "清掃の取消",
                        "受付スタッフへ確定を通知", "受付スタッフへ取消を通知", "カレンダーに載せる", "カレンダーから消す")) {
                    check(method + "・失敗する処理：" + broken, history("順に呼ぶ", method, broken), history("知らせる", method, broken));
                }
            }
        }
        if (failures > 0) {
            System.out.println("NG が " + failures + " 件あります");
            System.exit(1);
        }
        System.out.println("すべて OK");
    }

    static void confirmThenCancel(String form) {
        Scene s = new Scene(form, PaymentMethod.CARD);
        s.confirm.run(s.r);
        check("確定：起きたことと順番", CONFIRMED_EVENTS, s.rec.events);
        check("　保存先の状態", ReservationStatus.CONFIRMED, s.rec.stored);
        check("　カレンダー", Set.of("R001"), s.rec.onCalendar);
        s.rec.events.clear();
        s.cancel.run(s.r, 1_000);
        check("取消：起きたことと順番", CANCELLED_EVENTS, s.rec.events);
        check("　保存先の状態", ReservationStatus.CANCELLED, s.rec.stored);
        check("　カレンダー", Set.of(), s.rec.onCalendar);
        check("　失敗の記録", List.of(), s.failed());
    }

    static void afterwardsFails(String form) {
        Scene s = new Scene(form, PaymentMethod.CARD);
        s.rec.broken.addAll(List.of("清掃の手配", "清掃の取消"));
        s.confirm.run(s.r);
        check("清掃の手配が失敗：ほかの処理は動く", without(CONFIRMED_EVENTS, "清掃の手配 R001"), s.rec.events);
        check("　保存先の状態は確定のまま", ReservationStatus.CONFIRMED, s.rec.stored);
        check("　失敗の記録は1件", List.of("R001 清掃の手配に失敗"), s.failed());
        s.rec.events.clear();
        s.cancel.run(s.r, 1_000);
        check("清掃の取消が失敗：ほかの処理は動く", without(CANCELLED_EVENTS, "清掃の取消 R001"), s.rec.events);
        check("　保存先の状態は取消のまま", ReservationStatus.CANCELLED, s.rec.stored);
        check("　失敗の記録が1件増える", List.of("R001 清掃の手配に失敗", "R001 清掃の取消に失敗"), s.failed());
    }

    static void saveFails(String form) {
        Scene s = new Scene(form, PaymentMethod.CARD);
        s.rec.broken.add("保存");
        checkThrows("確定の保存が失敗：例外で止まる", "保存に失敗", () -> s.confirm.run(s.r));
        check("　保存先の状態は仮予約のまま", ReservationStatus.TENTATIVE, s.rec.stored);
        check("　あとの処理は動かない", CONFIRMED_EVENTS.subList(0, 1), s.rec.events);
        check("　失敗の記録もない", List.of(), s.failed());

        Scene c = new Scene(form, PaymentMethod.CARD);
        c.confirm.run(c.r);
        c.rec.events.clear();
        c.rec.broken.add("保存");
        checkThrows("取消の保存が失敗：例外で止まる", "保存に失敗", () -> c.cancel.run(c.r, 1_000));
        check("　保存先の状態は確定のまま", ReservationStatus.CONFIRMED, c.rec.stored);
        check("　あとの処理は動かない", CANCELLED_EVENTS.subList(0, 2), c.rec.events);
        check("　失敗の記録もない", List.of(), c.failed());
    }

    static void paymentFails(String form) {
        Scene s = new Scene(form, PaymentMethod.CARD);
        s.rec.broken.add("支払い");
        checkThrows("支払いが失敗：例外で止まる", "支払いに失敗", () -> s.confirm.run(s.r));
        check("　状態は仮予約のまま", ReservationStatus.TENTATIVE, s.r.status());
        check("　保存も、あとの処理もしない", List.of(), s.rec.events);
        check("　失敗の記録もない", List.of(), s.failed());
    }

    static void wrongStatus(String form) {
        String message = "この操作ができる状態ではありません：";
        Scene s = new Scene(form, PaymentMethod.CARD);
        checkThrows("仮予約は、この操作では取り消せない", message + "TENTATIVE", () -> s.cancel.run(s.r, 1_000));
        check("　何も起きない", List.of(), s.rec.events);
        s.confirm.run(s.r);
        checkThrows("確定は、二度できない", message + "CONFIRMED", () -> s.confirm.run(s.r));
        check("　2回目は、何も起きない", CONFIRMED_EVENTS, s.rec.events);
    }

    /** broken の処理だけが失敗するときに、確定して取り消す。操作のたびに、結果を書き出す。
     * 例外で止まったら、その予約は使わず、そこで終わる（次の操作は、保存先から読み出し直して始めるため）。 */
    static List<String> history(String form, PaymentMethod method, String broken) {
        Scene s = new Scene(form, method);
        s.rec.broken.add(broken);
        List<String> states = new ArrayList<>();
        for (Runnable operation : List.<Runnable>of(() -> s.confirm.run(s.r), () -> s.cancel.run(s.r, 1_000))) {
            String thrown = "なし";
            try {
                operation.run();
            } catch (RuntimeException e) {
                thrown = e.getMessage();
            }
            states.add(s.state() + " 例外=" + thrown);
            if (!thrown.equals("なし")) break;
        }
        return states;
    }

    /** 順に呼ぶ形で、確定の1行だけを足し、取消の1行を忘れたとき。 */
    static void forgottenCancel() {
        Scene s = new Scene("順に呼ぶ", PaymentMethod.CARD);
        s.confirm.run(s.r);
        s.cancel.run(s.r, 1_000);
        check("状態は取消", ReservationStatus.CANCELLED, s.r.status());
        check("取り消した予約が、カレンダーに残る", Set.of("R001"), s.rec.onCalendar);
        check("失敗の記録もない", List.of(), s.failed());
    }

    /** 知らせる形で、受け手の登録の1行を忘れたとき。 */
    static void forgottenRegistration() {
        Scene s = new Scene("知らせる", PaymentMethod.CARD);
        s.confirm.run(s.r);
        check("カレンダー以外の処理は動く", without(CONFIRMED_EVENTS, "カレンダーに載せる R001"), s.rec.events);
        check("確定した予約が、カレンダーに載らない", Set.of(), s.rec.onCalendar);
        check("失敗の記録もない", List.of(), s.failed());
    }

    static List<String> without(List<String> events, String removed) {
        return events.stream().filter(e -> !e.equals(removed)).toList();
    }

    static void checkThrows(String what, String message, Runnable operation) {
        String actual = "例外は起きなかった";
        try {
            operation.run();
        } catch (RuntimeException e) {
            actual = e.getMessage();
        }
        check(what, message, actual);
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
