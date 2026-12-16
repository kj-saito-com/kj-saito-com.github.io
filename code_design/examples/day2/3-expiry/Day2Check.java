import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.List;
import java.util.Map;
import java.util.Objects;

import rental.Customer;
import rental.PaymentMethod;
import rental.PriceTable;
import rental.RecordingMailer;
import rental.RecurringResult;
import rental.Reservation;
import rental.ReservationRepository;
import rental.ReservationStatus;
import rental.Room;
import rental.SlotTakenException;
import rental.TimeSlot;

/**
 * 写す形・組み立てを出す形・公開する形に、同じ予約をして結果を確かめる。
 * 1. 仕様から決めた期待値と合うこと（同じ誤りがどの形にもあると、2 だけでは見つからないため）
 * 2. 3つの形の結果が一致すること（失効の日時は、実行するたびに変わるので、1 だけで確かめる）
 */
public class Day2Check {
    private static final List<String> FORMS = List.of("写す", "組み立てを出す", "公開する");
    private static final Room ROOM = new Room("会議室A", 3);
    private static final Customer CUSTOMER = new Customer("青葉商事", "card-001");
    private static final Customer OTHER = new Customer("若葉物産", "card-002");
    // 毎週火曜の 10:00〜12:00 を、4週分
    private static final List<TimeSlot> WEEKS = List.of(
            slot(LocalDate.of(2027, 2, 2)), slot(LocalDate.of(2027, 2, 9)),
            slot(LocalDate.of(2027, 2, 16)), slot(LocalDate.of(2027, 2, 23)));
    private static int failures = 0;

    interface Web { Reservation reserve(Room room, Customer customer, TimeSlot slot, PaymentMethod method); }
    interface Recurring { RecurringResult reserveWeekly(Room room, Customer customer, List<TimeSlot> slots, PaymentMethod method); }

    /** 2つの入口と、使う部品の一式。形ごとに新しく作る。 */
    static class Scene {
        final ReservationRepository reservations = new ReservationRepository();
        final RecordingMailer mailer = new RecordingMailer();
        final Web web;
        final Recurring recurring;

        Scene(String form, int hourlyPrice) {
            PriceTable prices = new PriceTable(Map.of(ROOM.name(), hourlyPrice));
            switch (form) {
                case "写す" -> {
                    web = new rental.copied.WebReservationService(reservations, prices, mailer)::reserve;
                    recurring = new rental.copied.RecurringReservationService(reservations, prices, mailer)::reserveWeekly;
                }
                case "組み立てを出す" -> {
                    var factory = new rental.factory.ReservationFactory(prices);
                    web = new rental.factory.WebReservationService(reservations, factory, mailer)::reserve;
                    recurring = new rental.factory.RecurringReservationService(reservations, factory, mailer)::reserveWeekly;
                }
                case "公開する" -> {
                    var service = new rental.webcreate.WebReservationService(reservations, prices, mailer);
                    web = service::reserve;
                    recurring = new rental.webcreate.RecurringReservationService(reservations, service, mailer)::reserveWeekly;
                }
                default -> throw new IllegalArgumentException(form);
            }
        }
    }

    public static void main(String[] args) {
        for (String form : FORMS) {
            System.out.println("【" + form + "形】");
            reserveFromWeb(form);
            reserveTakenSlot(form);
            reserveWeekly(form);
            reserveWeeklyAllTaken(form);
            changeHourlyPrice(form);
        }
        System.out.println("【3つの形の一致】");
        for (PaymentMethod method : PaymentMethod.values()) {
            List<String> expected = results(FORMS.get(0), method);
            for (String form : FORMS.subList(1, FORMS.size())) {
                check(method + "：写す形と" + form + "形の、予約・結果・メール", expected, results(form, method));
            }
        }
        if (failures > 0) {
            System.out.println("NG が " + failures + " 件あります");
            System.exit(1);
        }
        System.out.println("すべて OK");
    }

    static void reserveFromWeb(String form) {
        Scene s = new Scene(form, 3_000);
        LocalDateTime before = LocalDateTime.now();
        Reservation r = s.web.reserve(ROOM, CUSTOMER, WEEKS.get(0), PaymentMethod.CARD);
        LocalDateTime after = LocalDateTime.now();
        check("Web から、1時間3,000円の部屋を2時間予約：料金", 6_000, r.price());
        check("　無料取消の期限（2月2日の3日前）", LocalDate.of(2027, 1, 30), r.freeCancelUntil());
        check("　状態", ReservationStatus.TENTATIVE, r.status());
        check("　支払い方法", PaymentMethod.CARD, r.paymentMethod());
        check("　部屋・お客さん・枠", List.of(ROOM, CUSTOMER, WEEKS.get(0)), List.of(r.room(), r.customer(), r.slot()));
        check("　保存した予約", List.of(r), s.reservations.all());
        check("　メール", List.of("予約受付 青葉商事 2027-02-02"), s.mailer.sent());
        checkExpiry(r, before, after);
    }

    static void reserveTakenSlot(String form) {
        Scene s = new Scene(form, 3_000);
        Reservation first = s.web.reserve(ROOM, OTHER, WEEKS.get(0), PaymentMethod.CARD);
        Object actual = "例外は起きなかった";
        try {
            s.web.reserve(ROOM, CUSTOMER, WEEKS.get(0), PaymentMethod.CARD);
        } catch (RuntimeException e) {
            actual = e.getClass();
        }
        check("Web から、埋まっている枠を予約：例外になる", SlotTakenException.class, actual);
        check("　無料取消の日数の設定が変わっても、同じ部屋とみなす", true,
                s.reservations.existsOverlap(new Room(ROOM.name(), 5), WEEKS.get(0)));
        check("　保存した予約は、増えない", List.of(first), s.reservations.all());
        check("　メールは、増えない", 1, s.mailer.sent().size());
    }

    static void reserveWeekly(String form) {
        Scene s = new Scene(form, 3_000);
        // 3週目は、ほかのお客さんの予約で埋まっている
        Reservation other = s.web.reserve(ROOM, OTHER, WEEKS.get(2), PaymentMethod.CARD);
        LocalDateTime before = LocalDateTime.now();
        RecurringResult result = s.recurring.reserveWeekly(ROOM, CUSTOMER, WEEKS, PaymentMethod.MONTHLY_BILLING);
        LocalDateTime after = LocalDateTime.now();
        check("定期で4週分、うち1週は埋まっている：取れた枠", List.of(WEEKS.get(0), WEEKS.get(1), WEEKS.get(3)),
                result.created().stream().map(Reservation::slot).toList());
        check("　埋まっていた枠", List.of(WEEKS.get(2)), result.taken());
        check("　料金", List.of(6_000, 6_000, 6_000), result.created().stream().map(Reservation::price).toList());
        check("　無料取消の期限", List.of(LocalDate.of(2027, 1, 30), LocalDate.of(2027, 2, 6), LocalDate.of(2027, 2, 20)),
                result.created().stream().map(Reservation::freeCancelUntil).toList());
        for (Reservation r : result.created()) {
            check("　" + r.slot().date() + "：状態と支払い方法",
                    List.of(ReservationStatus.TENTATIVE, PaymentMethod.MONTHLY_BILLING), List.of(r.status(), r.paymentMethod()));
            checkExpiry(r, before, after);
        }
        check("　保存した予約", List.of(other, result.created().get(0), result.created().get(1), result.created().get(2)),
                s.reservations.all());
        check("　メールは、1通にまとまる", List.of("予約受付 若葉物産 2027-02-16",
                "定期予約の受付 青葉商事 取れた日[2027-02-02, 2027-02-09, 2027-02-23] 埋まっていた日[2027-02-16]"), s.mailer.sent());
    }

    static void reserveWeeklyAllTaken(String form) {
        Scene s = new Scene(form, 3_000);
        for (TimeSlot slot : WEEKS) s.web.reserve(ROOM, OTHER, slot, PaymentMethod.CARD);
        RecurringResult result = s.recurring.reserveWeekly(ROOM, CUSTOMER, WEEKS, PaymentMethod.CARD);
        check("定期で、全部の週が埋まっている：取れた予約は0件", List.of(), result.created());
        check("　埋まっていた枠", WEEKS, result.taken());
        check("　保存した予約は、増えない", 4, s.reservations.all().size());
        check("　メールは、1通だけ増える", 5, s.mailer.sent().size());
    }

    /** 料金表の数字だけを変える。組み立てのコードは、同じものを使う。 */
    static void changeHourlyPrice(String form) {
        Scene s = new Scene(form, 3_300);
        check("料金表の時間単価を3,300円に変えて、2時間予約：Web の料金", 6_600,
                s.web.reserve(ROOM, CUSTOMER, WEEKS.get(0), PaymentMethod.CARD).price());
        check("　定期の料金", List.of(6_600),
                s.recurring.reserveWeekly(ROOM, CUSTOMER, List.of(WEEKS.get(1)), PaymentMethod.CARD)
                        .created().stream().map(Reservation::price).toList());
    }

    /** Web で1件予約してから、定期で4週分を予約し、保存した予約・定期の結果・メールを書き出す。 */
    static List<String> results(String form, PaymentMethod method) {
        Scene s = new Scene(form, 3_000);
        s.web.reserve(ROOM, OTHER, WEEKS.get(2), method);
        RecurringResult result = s.recurring.reserveWeekly(ROOM, CUSTOMER, WEEKS, method);
        return List.of(describe(s.reservations.all()), describe(result.created()),
                result.taken().toString(), s.mailer.sent().toString());
    }

    static String describe(List<Reservation> reservations) {
        return reservations.stream().map(r -> List.of(r.room(), r.customer(), r.slot(), r.paymentMethod(),
                r.price(), r.freeCancelUntil(), r.status()).toString()).toList().toString();
    }

    /** 失効の日時が、受付の前後で取った日時の、それぞれ3日後の間にあることを確かめる。 */
    static void checkExpiry(Reservation r, LocalDateTime before, LocalDateTime after) {
        boolean ok = !r.expiresAt().isBefore(before.plusDays(3)) && !r.expiresAt().isAfter(after.plusDays(3));
        report("　失効の日時は、受付の日時の3日後", ok, "受付 " + before + "〜" + after + " / 失効 " + r.expiresAt());
    }

    private static TimeSlot slot(LocalDate date) {
        return new TimeSlot(date, LocalTime.of(10, 0), LocalTime.of(12, 0));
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
