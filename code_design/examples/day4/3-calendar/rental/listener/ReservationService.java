package rental.listener;

import java.util.List;
import java.util.Map;

import rental.FailureLog;
import rental.Payment;
import rental.PaymentMethod;
import rental.Reservation;
import rental.ReservationRepository;
import rental.ReservationStatus;
import rental.RoomSlots;

/** 予約の確定・取消。延長は、この回では変わらないので置いていない。 */
public class ReservationService {
    // 支払い方法と、その処理をする部品の対応
    private final Map<PaymentMethod, Payment> payments;
    // 部屋の空き枠
    private final RoomSlots slots;
    // 予約の保存先
    private final ReservationRepository reservations;
    // 確定・取消を知らせる相手（受け手）の一覧
    private final List<ReservationListener> listeners;
    // 失敗の記録
    private final FailureLog failures;

    public ReservationService(
            Map<PaymentMethod, Payment> payments,
            RoomSlots slots,
            ReservationRepository reservations,
            List<ReservationListener> listeners,
            FailureLog failures) {
        this.payments = payments;
        this.slots = slots;
        this.reservations = reservations;
        this.listeners = listeners;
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
        // 確定を、受け手に順に知らせる
        for (ReservationListener listener : listeners) {
            afterwards(listener.getClass().getSimpleName(), r, () -> listener.confirmed(r));
        }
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
        // 取消を、受け手に順に知らせる
        for (ReservationListener listener : listeners) {
            afterwards(listener.getClass().getSimpleName(), r, () -> listener.cancelled(r));
        }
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
