package rental.sequential;

import java.util.Map;

import rental.CleaningService;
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

/** 予約の確定・取消。延長は、この回では変わらないので置いていない。 */
public class ReservationService {
    // 支払い方法と、その処理をする部品の対応
    private final Map<PaymentMethod, Payment> payments;
    // 部屋の空き枠
    private final RoomSlots slots;
    // 予約の保存先
    private final ReservationRepository reservations;
    // メールを送る部品
    private final Mailer mailer;
    // 清掃を手配する部品
    private final CleaningService cleaning;
    // 受付スタッフに知らせる部品
    private final FrontDesk frontDesk;
    // 社内の共有カレンダーにつなぐ部品
    private final SharedCalendar calendar;
    // 足す
    // 鍵のサービスにつなぐ部品
    private final KeyService keys;
    // 失敗の記録
    private final FailureLog failures;

    public ReservationService(
            Map<PaymentMethod, Payment> payments,
            RoomSlots slots,
            ReservationRepository reservations,
            Mailer mailer,
            CleaningService cleaning,
            FrontDesk frontDesk,
            SharedCalendar calendar,
            // 足す
            KeyService keys,
            FailureLog failures) {
        this.payments = payments;
        this.slots = slots;
        this.reservations = reservations;
        this.mailer = mailer;
        this.cleaning = cleaning;
        this.frontDesk = frontDesk;
        this.calendar = calendar;
        // 足す
        this.keys = keys;
        this.failures = failures;
    }

    // 仮予約を確定する
    public void confirm(Reservation r) {
        // 仮予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.TENTATIVE);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onConfirm(r);
        // 成功したら、予約を確定にする
        r.setStatus(ReservationStatus.CONFIRMED);
        // 予約を保存する。ここまでが確定
        reservations.save(r);
        // 直す（発行とメールを、一つのまとまりにする）
        afterwards("暗証番号の発行と確定のメール", r, () -> {
            // 確定：入室用の暗証番号を発行する
            String entryCode = keys.issueCode(r);
            // 確定：暗証番号を載せて、確定のメールを送る
            mailer.sendConfirmed(r, entryCode);
        });
        // 確定：清掃を手配する
        afterwards("清掃の手配", r, () -> cleaning.arrange(r));
        // 確定：受付スタッフに、確定を知らせる
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyConfirmed(r));
        // 確定：カレンダーに載せる
        afterwards("カレンダーに載せる", r, () -> calendar.add(r));
    }

    // 確定した予約を、利用の前に取り消す
    public void cancel(Reservation r, int cancelFee) {
        // 確定した予約でなければ、例外を投げて止まる
        requireStatus(r, ReservationStatus.CONFIRMED);
        // 支払いの処理を、先にする
        payments.get(r.paymentMethod()).onCancel(r, cancelFee);
        // 成功したら、予約を取消にして、枠を空ける
        r.setStatus(ReservationStatus.CANCELLED);
        slots.release(r);
        // 予約を保存する。ここまでが取消
        reservations.save(r);
        // 取消：取消のメールを送る
        afterwards("取消のメール", r, () -> mailer.sendCancelled(r));
        // 取消：清掃の手配を取り消す
        afterwards("清掃の取消", r, () -> cleaning.cancelFor(r));
        // 取消：受付スタッフに、取消を知らせる
        afterwards("受付スタッフへの通知", r, () -> frontDesk.notifyCancelled(r));
        // 取消：カレンダーから消す
        afterwards("カレンダーから消す", r, () -> calendar.remove(r));
    }

    // 保存のあとの処理を動かす。失敗しても止めず、記録して先に進む
    private void afterwards(String what, Reservation r, Runnable task) {
        try {
            task.run();
        } catch (RuntimeException e) {
            failures.record(what, r, e);
        }
    }

    private static void requireStatus(Reservation r, ReservationStatus expected) {
        if (r.status() != expected) {
            throw new IllegalStateException("この操作ができる状態ではありません：" + r.status());
        }
    }
}
