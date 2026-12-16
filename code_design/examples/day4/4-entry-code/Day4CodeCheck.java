import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import rental.CleaningService;
import rental.Customer;
import rental.FailureLog;
import rental.FrontDesk;
import rental.KeyService;
import rental.Mailer;
import rental.Payment;
import rental.PaymentMethod;
import rental.Reservation;
import rental.ReservationRepository;
import rental.ReservationStatus;
import rental.RoomSlots;
import rental.SharedCalendar;

/**
 * 問い2。確定のメールに、入室用の暗証番号を載せたときの動きを、2つの形で確かめる。
 * 1. 暗証番号を発行してから、その番号を載せてメールを送る
 * 2. 発行に失敗したら、メールは送らない。予約は確定のままで、清掃の手配からあとの処理は動く
 */
public class Day4CodeCheck {
    private static final List<String> AFTER_MAIL = List.of("清掃の手配", "受付スタッフへ確定を通知", "カレンダーに載せる");
    private static int failures = 0;

    /** 起きたことを、順番に記録するだけの部品。 */
    static class Recorder implements Payment, RoomSlots, ReservationRepository, Mailer, CleaningService, FrontDesk, SharedCalendar, KeyService {
        final List<String> events = new ArrayList<>();
        boolean keyServiceDown = false;

        @Override public void onConfirm(Reservation r) { events.add("支払い"); }
        @Override public void onCancel(Reservation r, int cancelFee) { events.add("支払い（取消）"); }
        @Override public void onExtend(Reservation r, int extraPrice) { throw new AssertionError("この確認では、延長しない"); }
        @Override public void release(Reservation r) { events.add("枠を空ける"); }
        @Override public void save(Reservation r) { events.add("保存 " + r.status()); }
        @Override public String issueCode(Reservation r) {
            if (keyServiceDown) throw new IllegalArgumentException("暗証番号を発行できない");
            events.add("暗証番号の発行");
            return "4821";
        }
        @Override public void sendConfirmed(Reservation r, String entryCode) { events.add("確定のメール 暗証番号=" + entryCode); }
        @Override public void sendCancelled(Reservation r) { events.add("取消のメール"); }
        @Override public void arrange(Reservation r) { events.add("清掃の手配"); }
        @Override public void cancelFor(Reservation r) { events.add("清掃の取消"); }
        @Override public void notifyConfirmed(Reservation r) { events.add("受付スタッフへ確定を通知"); }
        @Override public void notifyCancelled(Reservation r) { events.add("受付スタッフへ取消を通知"); }
        @Override public void add(Reservation r) { events.add("カレンダーに載せる"); }
        @Override public void remove(Reservation r) { events.add("カレンダーから消す"); }
    }

    interface Operations {
        void confirm(Reservation r);
        void cancel(Reservation r, int cancelFee);
    }

    static Operations create(String form, Recorder rec, FailureLog log) {
        Map<PaymentMethod, Payment> payments = Map.of(PaymentMethod.CARD, rec);
        if (form.equals("順に呼ぶ")) {
            var service = rental.sequential.AppSetup.create(payments, rec, rec, rec, rec, rec, rec, rec, log);
            return new Operations() {
                @Override public void confirm(Reservation r) { service.confirm(r); }
                @Override public void cancel(Reservation r, int cancelFee) { service.cancel(r, cancelFee); }
            };
        }
        var service = rental.listener.AppSetup.create(payments, rec, rec, rec, rec, rec, rec, rec, log);
        return new Operations() {
            @Override public void confirm(Reservation r) { service.confirm(r); }
            @Override public void cancel(Reservation r, int cancelFee) { service.cancel(r, cancelFee); }
        };
    }

    public static void main(String[] args) {
        for (String form : List.of("順に呼ぶ", "知らせる")) {
            System.out.println("【" + form + "形】");
            issueThenMail(form);
            issueFails(form);
        }
        if (failures > 0) {
            System.out.println("NG が " + failures + " 件あります");
            System.exit(1);
        }
        System.out.println("すべて OK");
    }

    static Reservation reservation() {
        return new Reservation("R001", new Customer("青葉商事", "card-001"), PaymentMethod.CARD, 6_000, LocalTime.of(12, 0));
    }

    static void issueThenMail(String form) {
        Recorder rec = new Recorder();
        FailureLog log = new FailureLog();
        Reservation r = reservation();
        Operations service = create(form, rec, log);
        service.confirm(r);
        check("確定：発行してから、その番号を載せてメールを送る",
                join(List.of("支払い", "保存 CONFIRMED", "暗証番号の発行", "確定のメール 暗証番号=4821"), AFTER_MAIL), rec.events);
        rec.events.clear();
        service.cancel(r, 1_000);
        check("取消：前と同じ",
                List.of("支払い（取消）", "枠を空ける", "保存 CANCELLED", "取消のメール", "清掃の取消", "受付スタッフへ取消を通知", "カレンダーから消す"), rec.events);
        check("　失敗の記録はない", 0, log.entries().size());
    }

    static void issueFails(String form) {
        Recorder rec = new Recorder();
        rec.keyServiceDown = true;
        FailureLog log = new FailureLog();
        Reservation r = reservation();
        create(form, rec, log).confirm(r);
        check("発行に失敗：メールは送らず、清掃の手配からあとは動く",
                join(List.of("支払い", "保存 CONFIRMED"), AFTER_MAIL), rec.events);
        check("　予約は確定のまま", ReservationStatus.CONFIRMED, r.status());
        check("　失敗の記録は1件", List.of("暗証番号を発行できない"),
                log.entries().stream().map(e -> e.cause().getMessage()).toList());
    }

    static List<String> join(List<String> first, List<String> second) {
        List<String> all = new ArrayList<>(first);
        all.addAll(second);
        return all;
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
