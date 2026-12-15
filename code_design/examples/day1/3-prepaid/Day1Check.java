import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import rental.BillingLedger;
import rental.Customer;
import rental.InsufficientBalanceException;
import rental.PaymentMethod;
import rental.PrepaidLedger;
import rental.RecordingCardGateway;
import rental.Reservation;
import rental.ReservationStatus;

/**
 * switch の形と Strategy の形に、同じ操作をして結果を確かめる。
 * 1. 仕様から決めた期待値と合うこと（同じ誤りが両方の形にあると、2 だけでは見つからないため）
 * 2. 両方の形の結果が一致すること
 */
public class Day1Check {
    private static final LocalTime NOON = LocalTime.of(12, 0);
    private static final LocalTime ONE = LocalTime.of(13, 0);
    private static int failures = 0;

    interface Confirm { void run(Reservation r); }
    interface Cancel { void run(Reservation r, int cancelFee); }
    interface Extend { void run(Reservation r, LocalTime newEnd, int extraPrice); }

    /** 予約1件と、その支払いに使う部品の一式。形ごとに新しく作る。 */
    static class Scene {
        final String form;
        final BillingLedger billing = new BillingLedger();
        final RecordingCardGateway cards = new RecordingCardGateway();
        final PrepaidLedger prepaid = new PrepaidLedger();
        final Customer customer = new Customer("青葉商事", "card-001");
        final Reservation r;
        final Confirm confirm;
        final Cancel cancel;
        final Extend extend;

        Scene(String form, PaymentMethod method, int balance, int price) {
            this.form = form;
            this.r = new Reservation("R001", customer, method, price, NOON);
            if (balance > 0) prepaid.deposit(customer, balance);
            if (form.equals("switch")) {
                var service = rental.switchform.AppSetup.create(billing, cards, prepaid);
                confirm = service::confirm;
                cancel = service::cancel;
                extend = service::extend;
            } else {
                var service = rental.strategy.AppSetup.create(billing, cards, prepaid);
                confirm = service::confirm;
                cancel = service::cancel;
                extend = service::extend;
            }
        }

        int balance() { return prepaid.balanceOf(customer); }

        List<Integer> billedAmounts() {
            return billing.lines().stream().map(BillingLedger.Line::amount).toList();
        }

        String state() {
            return "状態=" + r.status() + " 終了=" + r.end() + " 追加料金=" + r.extraCharges()
                    + " 請求明細=" + billing.lines() + " カード=" + cards.calls() + " 残高=" + balance();
        }
    }

    public static void main(String[] args) {
        for (String form : List.of("switch", "Strategy")) {
            System.out.println("【" + form + " の形】");
            confirmThenCancel(form);
            confirmThenExtend(form);
            confirmWithoutEnoughBalance(form);
            extendWithoutEnoughBalance(form);
            monthlyBillingAndCard(form);
        }
        System.out.println("【前払いの登録を忘れたとき（Strategy の形）】");
        confirmWithoutRegistration();
        System.out.println("【両方の形の一致】");
        for (PaymentMethod method : PaymentMethod.values()) {
            check(method + "：確定・取消・延長の結果", history("switch", method), history("Strategy", method));
        }
        if (failures > 0) {
            System.out.println("NG が " + failures + " 件あります");
            System.exit(1);
        }
        System.out.println("すべて OK");
    }

    static void confirmThenCancel(String form) {
        Scene s = new Scene(form, PaymentMethod.PREPAID, 10_000, 6_000);
        s.confirm.run(s.r);
        check("残高10,000円で6,000円の予約を確定：残高", 4_000, s.balance());
        check("　状態", ReservationStatus.CONFIRMED, s.r.status());
        s.cancel.run(s.r, 1_000);
        check("取消料1,000円で取消：残高", 9_000, s.balance());
        check("　状態", ReservationStatus.CANCELLED, s.r.status());
    }

    static void confirmThenExtend(String form) {
        Scene s = new Scene(form, PaymentMethod.PREPAID, 10_000, 6_000);
        s.confirm.run(s.r);
        s.extend.run(s.r, ONE, 2_000);
        check("確定のあと、2,000円の延長：残高", 2_000, s.balance());
        check("　追加料金", List.of(2_000), s.r.extraCharges());
        check("　終了時刻", ONE, s.r.end());
        check("　状態", ReservationStatus.CONFIRMED, s.r.status());
    }

    static void confirmWithoutEnoughBalance(String form) {
        Scene s = new Scene(form, PaymentMethod.PREPAID, 5_000, 6_000);
        checkThrows("残高5,000円で6,000円の予約を確定：成立しない", InsufficientBalanceException.class,
                () -> s.confirm.run(s.r));
        check("　残高", 5_000, s.balance());
        check("　状態", ReservationStatus.TENTATIVE, s.r.status());
    }

    static void extendWithoutEnoughBalance(String form) {
        Scene s = new Scene(form, PaymentMethod.PREPAID, 5_000, 4_000);
        s.confirm.run(s.r);
        checkThrows("残高1,000円で2,000円の延長：成立しない", InsufficientBalanceException.class,
                () -> s.extend.run(s.r, ONE, 2_000));
        check("　残高", 1_000, s.balance());
        check("　追加料金", List.of(), s.r.extraCharges());
        check("　終了時刻", NOON, s.r.end());
        check("　状態", ReservationStatus.CONFIRMED, s.r.status());
    }

    static void monthlyBillingAndCard(String form) {
        Scene monthly = new Scene(form, PaymentMethod.MONTHLY_BILLING, 0, 6_000);
        monthly.confirm.run(monthly.r);
        check("月次請求で、6,000円の予約を確定：明細の金額", List.of(6_000), monthly.billedAmounts());
        monthly.cancel.run(monthly.r, 1_000);
        check("　取消料1,000円で取消", List.of(1_000), monthly.billedAmounts());

        Scene monthlyExtended = new Scene(form, PaymentMethod.MONTHLY_BILLING, 0, 6_000);
        monthlyExtended.confirm.run(monthlyExtended.r);
        monthlyExtended.extend.run(monthlyExtended.r, ONE, 2_000);
        check("　確定のあと、2,000円の延長", List.of(6_000, 2_000), monthlyExtended.billedAmounts());

        Scene card = new Scene(form, PaymentMethod.CARD, 0, 6_000);
        card.confirm.run(card.r);
        check("カードで、6,000円の予約を確定：カード会社への呼び出し",
                List.of("請求 R001 card-001 6000円"), card.cards.calls());
        card.cancel.run(card.r, 1_000);
        check("　取消料1,000円で取消",
                List.of("請求 R001 card-001 6000円", "返金 R001 5000円"), card.cards.calls());

        Scene cardExtended = new Scene(form, PaymentMethod.CARD, 0, 6_000);
        cardExtended.confirm.run(cardExtended.r);
        cardExtended.extend.run(cardExtended.r, ONE, 2_000);
        check("　確定のあと、2,000円の延長",
                List.of("請求 R001 card-001 6000円", "請求 R001 card-001 2000円"), cardExtended.cards.calls());
    }

    /** 「確定して取り消す」「確定して延長する」を行い、操作のたびに、支払いの結果と予約の状態を書き出す。 */
    static List<String> history(String form, PaymentMethod method) {
        List<String> states = new ArrayList<>();
        Scene a = new Scene(form, method, 10_000, 6_000);
        a.confirm.run(a.r);
        states.add(a.state());
        a.cancel.run(a.r, 1_000);
        states.add(a.state());
        Scene b = new Scene(form, method, 10_000, 6_000);
        b.confirm.run(b.r);
        b.extend.run(b.r, ONE, 2_000);
        states.add(b.state());
        return states;
    }

    /** 部品の登録を忘れたとき。Strategy の形で、前払いだけを Map に入れずに組み立てる。 */
    static void confirmWithoutRegistration() {
        PrepaidLedger prepaid = new PrepaidLedger();
        Customer customer = new Customer("青葉商事", "card-001");
        prepaid.deposit(customer, 10_000);
        var service = new rental.strategy.ReservationService(Map.of(
                PaymentMethod.MONTHLY_BILLING, new rental.strategy.MonthlyBilling(new BillingLedger()),
                PaymentMethod.CARD, new rental.strategy.CardPayment(new RecordingCardGateway())));
        Reservation r = new Reservation("R001", customer, PaymentMethod.PREPAID, 6_000, NOON);
        checkThrows("前払いの予約を確定：例外になる", NullPointerException.class, () -> service.confirm(r));
        check("　残高", 10_000, prepaid.balanceOf(customer));
        check("　状態", ReservationStatus.TENTATIVE, r.status());
    }

    /** ちょうど expected の例外が投げられたことを確かめる。 */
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
        report(what, Objects.equals(expected, actual), "期待 " + expected + " / 実際 " + actual);
    }

    private static void report(String what, boolean ok, String detail) {
        if (ok) {
            System.out.println("OK " + what);
        } else {
            System.out.println("NG " + what + "：" + detail);
            failures++;
        }
    }
}
